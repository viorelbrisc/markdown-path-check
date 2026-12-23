# Markdown Path Check

Catch broken links before moving a documentation folder or publishing a README. This small command-line tool checks relative paths, including images and reference definitions, without making network requests.

## Quick start

Download [check_links.py](check_links.py) or clone the project. Python 3.10 or later is the only dependency.

```sh
git clone https://github.com/limitwebdesign/markdown-path-check.git
cd markdown-path-check
python3 check_links.py .
python3 check_links.py /path/to/your/repository --json
```

Choose the repository root as the boundary. A relative path that resolves outside it is reported separately from a missing file. The report includes the source file, line number and target without the query or fragment.

## What gets checked

| Example | Behaviour |
| --- | --- |
| Local images and inline links | Resolve relative to the Markdown file. |
| Spaces and Unicode | Decode percent-encoded paths and accept angle-bracket destinations. |
| Fragment on a local path | Check that the file exists. Heading IDs are outside the scope of this tool. |
| Fenced examples and inline code | Skip common code spans and fenced blocks. |
| URLs, site-root paths and same-page anchors | Skip without attempting to reach a server. |

## Automation

Exit code **0** means all checked paths resolved. **1** means at least one path needs attention. **2** indicates an input error or a folder with no Markdown files. Use the JSON report as a build artifact when diagnosing a move.

This is a lightweight line-based scanner. It does not implement the full CommonMark grammar, resolve site-generator routes or validate fragments. Multiline links, complex nesting and embedded HTML need separate review. Use trusted local documentation trees and inspect paths before sharing reports.

## Contributing

Include a minimal document tree with a link that demonstrates the issue. Describe the expected relative destination. Keep test cases free of private paths and credentials.

Maintained by [Viorel Ciprian Brisc](https://www.limit.ro/viorel-brisc.html). For checks on exported HTML, see [HTML Preflight](https://github.com/LiMiT-Technologies/html-preflight).
