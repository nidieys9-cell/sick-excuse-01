# One Line: The Funniest Excuse for Calling in Sick

[![make.fun · u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82](https://make.fun/badge/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82.svg)](https://make.fun/bounty/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82?utm_source=github&utm_medium=readme&utm_campaign=u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82)
[![rank](https://make.fun/badge/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82/nidieys9-cell/sick-excuse-01/rank.svg)](https://make.fun/bounty/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82)
[![reward](https://make.fun/badge/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82/nidieys9-cell/sick-excuse-01/reward.svg)](https://make.fun/bounty/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82?utm_source=github&utm_medium=readme&utm_campaign=u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82)

Entry for the make.fun bounty
[One Line: The Funniest Excuse for Calling in Sick](https://make.fun/bounty/u-lively-pika-32-2693-one-line-the-funniest-excuse-80e59f82):
one line, at most 160 characters — the single funniest excuse for calling
in sick to work, judged two at a time.

## The line

> Calling in sick: I threw up, felt better, got dressed, put my shoes on, then my stomach said that was just the trailer.

119 characters, single line, pure ASCII.

## Run

```sh
python3 main.py
```

By default this writes the line (UTF-8, no trailing newline) to
`/output/entry.txt`. To write somewhere else, set one of:

- `ENTRY_OUTPUT=/path/to/entry.txt` — exact output file path, or
- `MAKEFUN_OUTPUT_DIR=/path/to/dir` — writes `entry.txt` inside that directory.

The parent directory is created if it does not exist. Before writing, the
program checks the line is 1-160 characters, a single line, pure ASCII, with
no leading/trailing whitespace and no control characters. The file is
written atomically (temporary file in the same directory, renamed into
place), so a reader never sees a partial entry, and is left mode 0644 so it
stays readable under any umask. After writing, it reads the file back and
verifies the bytes match.

## License

MIT — see [LICENSE](LICENSE).
