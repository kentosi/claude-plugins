#!/usr/bin/env python3
"""Build the trunk-threads viewer: a static page generated from TRUNK.md and threads/*.md.

Usage:
  build.py [PROJECT_DIR]   build PROJECT_DIR/.trunk/index.html and print its path
  build.py --hook          PostToolUse hook: rebuild only if the viewer already exists
                           and the edited file is TRUNK.md or threads/*.md
  build.py --if-exists [PROJECT_DIR]
                           rebuild only if the viewer already exists (SessionStart)

Standard library only (Python 3.8+). The markdown files are never modified.
"""
import datetime
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = '.trunk'
OUT_FILE = 'index.html'

# ---------------------------------------------------------------- markdown

CODE_RE = re.compile(r'`([^`]+)`')
LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
URL_RE = re.compile(r'(?<!["=>])\b(https?://[^\s<)]+[^\s<).,;:!?])')
THREAD_REF_RE = re.compile(r'(?<![\w/#=])threads/([A-Za-z0-9_-]+)\.md')


def safe_href(url):
    m = re.fullmatch(r'(?:\./)?threads/([A-Za-z0-9_-]+)\.md', url)
    if m:
        return '#t=' + m.group(1)
    if re.match(r'https?://', url):
        return url
    return None


def inline(text):
    """Render inline markdown to HTML. Input is raw text; output is escaped HTML."""
    slots = []

    def keep(fragment):
        slots.append(fragment)
        return '\x00%d\x00' % (len(slots) - 1)

    def code(m):
        inner = m.group(1)
        ref = re.fullmatch(r'threads/([A-Za-z0-9_-]+)\.md', inner)
        if ref:
            return keep('<a href="#t=%s"><code>%s</code></a>' % (ref.group(1), html.escape(inner)))
        return keep('<code>%s</code>' % html.escape(inner))

    def link(m):
        href = safe_href(m.group(2))
        label = html.escape(m.group(1))
        if not href:
            return keep(label)
        ext = '' if href.startswith('#') else ' target="_blank" rel="noopener"'
        return keep('<a href="%s"%s>%s</a>' % (html.escape(href), ext, label))

    text = CODE_RE.sub(code, text)
    text = LINK_RE.sub(link, text)
    text = THREAD_REF_RE.sub(lambda m: keep('<a href="#t=%s">%s</a>' % (m.group(1), html.escape(m.group(0)))), text)
    text = URL_RE.sub(lambda m: keep('<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(m.group(1)), html.escape(m.group(1)))), text)
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'~~(.+?)~~', r'<del>\1</del>', text)
    text = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', text)
    text = re.sub(r'(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])', r'<em>\1</em>', text)
    return re.sub('\x00(\\d+)\x00', lambda m: slots[int(m.group(1))], text)


def plain(text):
    """Markdown inline text to plain text (for summaries)."""
    text = LINK_RE.sub(r'\1', text)
    text = re.sub(r'[*_~`]', '', text)
    return re.sub(r'\s+', ' ', text).strip()


LIST_RE = re.compile(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$')


def strip_comments(text):
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


def parse_list(lines, start):
    """Parse a (possibly nested) list starting at lines[start]. Returns (items, next_index).
    Each item: {'text': str, 'children': [items], 'ordered': bool}."""
    items = []
    stack = [[None, items]]  # [indent of this level, list of items at this level]
    i = start
    last = None
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            # a blank line ends the list unless the next line continues it
            nxt = lines[i + 1] if i + 1 < len(lines) else ''
            if LIST_RE.match(nxt) or (nxt.startswith('  ') and nxt.strip()):
                i += 1
                continue
            break
        m = LIST_RE.match(line)
        if m:
            indent = len(m.group(1).replace('\t', '    '))
            if stack[0][0] is None:
                stack[0][0] = indent
            if indent > stack[-1][0] and last is not None:
                stack.append([indent, last['children']])
            else:
                while len(stack) > 1 and indent < stack[-1][0]:
                    stack.pop()
            item = {'text': m.group(3), 'children': [], 'ordered': m.group(2)[0].isdigit()}
            stack[-1][1].append(item)
            last = item
        elif line.startswith(' ') and last is not None:
            last['text'] += ' ' + line.strip()
        else:
            break
        i += 1
    return items, i


def render_list(items):
    if not items:
        return ''
    tag = 'ol' if items[0]['ordered'] else 'ul'
    out = ['<%s>' % tag]
    for it in items:
        out.append('<li>%s%s</li>' % (inline(it['text']), render_list(it['children'])))
    out.append('</%s>' % tag)
    return ''.join(out)


def render_table(rows):
    def cells(row):
        row = row.strip().strip('|')
        return [c.strip() for c in row.split('|')]
    head = cells(rows[0])
    out = ['<div class="table"><table><thead><tr>']
    out += ['<th>%s</th>' % inline(c) for c in head]
    out.append('</tr></thead><tbody>')
    for r in rows[2:]:
        out.append('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in cells(r)) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def md(text):
    """Render a block of markdown to HTML (paragraphs, lists, tables, code, headings)."""
    lines = strip_comments(text).split('\n')
    out = []
    para = []

    def flush():
        if para:
            out.append('<p>%s</p>' % inline(' '.join(s.strip() for s in para)))
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush()
            i += 1
            continue
        if line.lstrip().startswith('```'):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith('```'):
                j += 1
            out.append('<pre><code>%s</code></pre>' % html.escape('\n'.join(lines[i + 1:j])))
            i = j + 1
            continue
        h = re.match(r'^(#{1,6})\s+(.*)$', line)
        if h:
            flush()
            out.append('<h4>%s</h4>' % inline(h.group(2)))
            i += 1
            continue
        if line.lstrip().startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|?\s*:?-{2,}', lines[i + 1]):
            flush()
            j = i
            while j < len(lines) and lines[j].lstrip().startswith('|'):
                j += 1
            out.append(render_table(lines[i:j]))
            i = j
            continue
        if LIST_RE.match(line):
            flush()
            items, i = parse_list(lines, i)
            out.append(render_list(items))
            continue
        para.append(line)
        i += 1
    flush()
    return ''.join(out)


# ---------------------------------------------------------------- parsing

def split_sections(text):
    """Split markdown into (title, intro, [(heading, body), ...]) on '#' and '##' headings."""
    title, intro, sections = '', [], []
    current = None
    in_fence = False
    for line in text.split('\n'):
        if line.lstrip().startswith('```'):
            in_fence = not in_fence
        if not in_fence and re.match(r'^# (?!#)', line) and not title and current is None:
            title = line[2:].strip()
            continue
        if not in_fence and re.match(r'^## (?!#)', line):
            current = [line[3:].strip(), []]
            sections.append(current)
            continue
        (current[1] if current else intro).append(line)
    return title, '\n'.join(intro).strip(), [(h, '\n'.join(b).strip()) for h, b in sections]


def top_items(body):
    lines = strip_comments(body).split('\n')
    i = 0
    items = []
    while i < len(lines):
        if LIST_RE.match(lines[i]):
            got, i = parse_list(lines, i)
            items += got
        else:
            i += 1
    return items


LABEL_RE = re.compile(r'^\*\*(.+?):?\*\*:?\s*(.*)$')
SENTENCE_RE = re.compile(r'(?<=[.!?])\s+(?=[A-Z])')


def sentences(text):
    """Split prose into sentences, without splitting inside code spans or brackets."""
    parts, buf, depth = [], '', 0
    tokens = re.split(r'(`[^`]*`)', text)
    for tok in tokens:
        if tok.startswith('`'):
            buf += tok
            continue
        for piece in re.split(r'(\s+)', tok):
            buf += piece
            depth += piece.count('(') - piece.count(')')
            if depth <= 0 and re.search(r'[.!?]$', piece) and not re.search(r'\b(e\.g|i\.e|etc|vs)\.$', piece):
                parts.append(buf.strip())
                buf = ''
    if buf.strip():
        parts.append(buf.strip())
    return [p for p in parts if p]


def parse_trunk(path):
    with open(path, encoding='utf-8') as f:
        title, intro, sections = split_sections(f.read())
    name = re.sub(r'\s+[—-]\s+Trunk\s*$', '', title) or 'Trunk'
    blurb = re.split(r'This file is the main thread', strip_comments(intro))[0].strip()
    data = {'name': name, 'blurb': inline(' '.join(blurb.split())), 'now': [], 'sections': [],
            'decisions': [], 'index': []}
    for heading, body in sections:
        key = heading.lower()
        if key.startswith('where we are'):
            for it in top_items(body):
                m = LABEL_RE.match(it['text'])
                label, text = (m.group(1), m.group(2)) if m else ('', it['text'])
                entry = {'label': label, 'html': inline(text) if text else '', 'items': []}
                if it['children']:
                    entry['items'] = [inline(c['text']) for c in it['children']]
                elif label.lower().startswith(('next', 'focus')) and text:
                    parts = sentences(text)
                    if len(parts) > 1:
                        entry['items'] = [inline(p) for p in parts]
                        entry['html'] = ''
                if label.lower().startswith('parked') and plain(text) in ('', '—', '-', 'none'):
                    continue
                data['now'].append(entry)
        elif key == 'decisions':
            for it in top_items(body):
                refs = THREAD_REF_RE.findall(it['text'])
                text = it['text']
                tail = re.search(r'\s+[—-]\s+\((?:main thread|threads/[^)]+)\)\s*$', text)
                if tail:
                    text = text[:tail.start()]
                data['decisions'].append({'html': inline(text) + render_list(it['children']),
                                          'thread': refs[-1] if refs else None,
                                          'superseded': text.lstrip().startswith('~~')})
        elif key == 'threads':
            for it in top_items(body):
                m = re.match(r'^\[(\w+)\]\s*(.*)$', it['text'])
                if not m:
                    continue
                status, rest = m.group(1).lower(), m.group(2)
                ref = THREAD_REF_RE.search(rest)
                slug = ref.group(1) if ref else None
                rest = re.sub(r'\s*→?\s*threads/[A-Za-z0-9_-]+\.md\s*$', '', rest).strip()
                parts = re.split(r'\s+—\s+', rest, maxsplit=1)
                data['index'].append({'status': status, 'title': parts[0].strip(), 'slug': slug,
                                      'summary': parts[1].strip() if len(parts) > 1 else ''})
        else:
            data['sections'].append({'title': heading, 'html': md(body)})
    return data


PENDING = re.compile(r'^\s*_?\*?pending\.?\*?_?\s*$', re.I)


def parse_thread(path, slug):
    with open(path, encoding='utf-8') as f:
        title, intro, sections = split_sections(f.read())
    meta = {}
    for line in intro.split('\n'):
        m = re.match(r'^([A-Za-z ]+):\s*(.*)$', line.strip())
        if m:
            meta[m.group(1).strip().lower()] = m.group(2).strip()
    t = {'slug': slug, 'title': re.sub(r'^Thread:\s*', '', title) or slug,
         'status': meta.get('status', '').lower() or None,
         'from': inline(meta.get('opened from', '')), 'question': '', 'questionText': '',
         'conclusion': '', 'sections': []}
    seen = set()
    for heading, body in sections:
        key = heading.lower()
        if key in seen:  # tolerate accidental duplicate headings
            continue
        seen.add(key)
        if key == 'question':
            t['question'] = md(body)
            t['questionText'] = plain(strip_comments(body))
        elif key == 'conclusion':
            if body.strip() and not PENDING.match(body):
                t['conclusion'] = md(body)
        elif body.strip():
            t['sections'].append({'title': heading, 'html': md(body)})
    return t


def git_dates(project):
    """slug -> (first commit date, last commit date) for threads/*.md, from git."""
    dates = {}
    try:
        out = subprocess.run(['git', '-C', project, 'log', '--format=%x01%as', '--name-only', '--', 'threads'],
                             capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return dates
    day = None
    for line in out.split('\n'):
        if line.startswith('\x01'):
            day = line[1:].strip()
            continue
        m = re.match(r'^threads/([A-Za-z0-9_-]+)\.md$', line.strip())
        if m and day:
            first, last = dates.get(m.group(1), (day, day))
            dates[m.group(1)] = (min(first, day), max(last, day))
    return dates


def build(project):
    project = os.path.abspath(project)
    trunk_path = os.path.join(project, 'TRUNK.md')
    if not os.path.isfile(trunk_path):
        raise SystemExit('No TRUNK.md in %s. Run /trunk-init first.' % project)
    trunk = parse_trunk(trunk_path)

    threads = {}
    tdir = os.path.join(project, 'threads')
    if os.path.isdir(tdir):
        for fn in sorted(os.listdir(tdir)):
            if fn.endswith('.md'):
                slug = fn[:-3]
                threads[slug] = parse_thread(os.path.join(tdir, fn), slug)
                threads[slug]['mtime'] = os.path.getmtime(os.path.join(tdir, fn))

    dates = git_dates(project)
    order = []
    for pos, entry in enumerate(trunk['index']):
        slug = entry['slug']
        t = threads.get(slug) if slug else None
        if t is None:
            t = {'slug': slug or 'missing-%d' % pos, 'title': entry['title'], 'status': None, 'from': '',
                 'question': '', 'questionText': '', 'conclusion': '', 'sections': [], 'missing': True, 'mtime': 0}
            threads[t['slug']] = t
        t['indexStatus'] = entry['status']
        summary = plain(entry['summary'])
        t['summary'] = summary[:1].upper() + summary[1:]
        t['indexTitle'] = entry['title']
        t['pos'] = pos
        order.append(t['slug'])
    for slug, t in threads.items():
        if slug not in order:
            t['pos'] = len(order)
            t['unindexed'] = True
            order.append(slug)

    for slug in order:
        t = threads[slug]
        t['status'] = t.get('status') or t.get('indexStatus') or 'open'
        if t['status'] not in ('open', 'parked', 'closed'):
            t['status'] = 'open'
        if t.get('indexTitle'):
            t['title'] = t['indexTitle']
        if not t.get('summary'):
            t['summary'] = sentences(t['questionText'])[0] if t['questionText'] else ''
        first, last = dates.get(slug, (None, None))
        mday = datetime.date.fromtimestamp(t['mtime']).isoformat() if t.get('mtime') else None
        t['opened'] = first or mday
        t['updated'] = max(filter(None, [last, mday])) if (last or mday) else None
        t['mismatch'] = bool(t.get('indexStatus') and t['status'] != t['indexStatus'])
        t['decisions'] = [d['html'] for d in trunk['decisions'] if d['thread'] == slug]
        for k in ('mtime', 'indexTitle', 'questionText'):
            t.pop(k, None)

    data = {
        'trunk': {k: trunk[k] for k in ('name', 'blurb', 'now', 'sections')},
        'decisions': trunk['decisions'],
        'threads': [threads[s] for s in order],
        'generated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
    }
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/').replace('<!--', '<\\!--')
    with open(os.path.join(HERE, 'template.html'), encoding='utf-8') as f:
        page = f.read()
    page = page.replace('__TITLE__', html.escape(trunk['name'])).replace('/*__DATA__*/{}', payload)

    out_dir = os.path.join(project, OUT_DIR)
    os.makedirs(out_dir, exist_ok=True)
    ignore = os.path.join(out_dir, '.gitignore')
    if not os.path.exists(ignore):
        with open(ignore, 'w') as f:
            f.write('# Generated by the trunk-threads viewer (/trunk-view)\n*\n')
    out = os.path.join(out_dir, OUT_FILE)
    tmp = out + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(page)
    os.replace(tmp, out)
    return out


def main(argv):
    if argv and argv[0] == '--hook':
        try:
            event = json.load(sys.stdin)
        except Exception:
            return 0
        project = event.get('cwd') or os.environ.get('CLAUDE_PROJECT_DIR') or '.'
        project = os.environ.get('CLAUDE_PROJECT_DIR') or project
        path = (event.get('tool_input') or {}).get('file_path') or ''
        rel = os.path.relpath(os.path.abspath(path), os.path.abspath(project)) if path else ''
        if not (rel == 'TRUNK.md' or re.fullmatch(r'threads/[^/]+\.md', rel)):
            return 0
        if not os.path.isfile(os.path.join(project, OUT_DIR, OUT_FILE)):
            return 0
        try:
            build(project)
        except BaseException:
            pass
        return 0
    if argv and argv[0] == '--if-exists':
        project = argv[1] if len(argv) > 1 else os.environ.get('CLAUDE_PROJECT_DIR', '.')
        if os.path.isfile(os.path.join(project, OUT_DIR, OUT_FILE)) and os.path.isfile(os.path.join(project, 'TRUNK.md')):
            try:
                build(project)
            except BaseException:
                pass
        return 0
    project = argv[0] if argv else os.environ.get('CLAUDE_PROJECT_DIR', '.')
    print(build(project))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
