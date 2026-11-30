# Pets Complain: One Line, One Laugh

A one-line complaint from a dog to its human — the dog was taught to
"speak" on command, then scolded for doing exactly that in the middle
of the night.

## The entry

> You taught me 'speak', then punished me for using it at 3 a.m. — pick a lane, human.

The joke is the human's own contradiction: the dog did precisely what
it was trained to do, at the hour when the training apparently stops
counting, and got punished for it. "Pick a lane, human" is the dog
calling out the mixed signals — a grievance only a trained dog's day
could produce, with no setup and no filler.

## The gate

`/output/entry.txt` must be UTF-8 text of 1 to 140 characters, not only
whitespace, on a single line. This entry is 84 characters (86 bytes),
one line, no trailing newline.

## How to run

```sh
python3 main.py
```

This writes `entry.txt` to `/output/` by default. To write elsewhere, set
`MAKEFUN_OUTPUT_DIR`:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Other flags:

```sh
python3 main.py --self-test    # run the validate() checks (incl. negative cases)
python3 main.py --verify-only  # write the entry and print its sha256
```

`main.py` uses only the Python standard library, is deterministic, and uses
no network, clock, or randomness. It validates the entry before writing,
then reads the file back and asserts the bytes match what was written.
