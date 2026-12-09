# Sona Kids Education

Learning and games for **blind and sighted children**. Built with Python and **GTK 3**,
packaged for **NixOS**. Free software under the **GNU GPL v3 or later**.

## What children learn

* **Letters**: A to Z with words and braille dots, finding letters on the keyboard, first
  letters, alphabet order and braille.
* **Numbers**: 0 to 20, a counting game, finding number keys, before and after, and adding.
* **Shapes**: twelve shapes with big pictures and things to feel at home, riddles, and shapes
  around us.
* **Colors**: eleven colors and what they are like, and mixing colors.
* **Days and Months**: the days of the week and the months of the year.

Each part has cards to learn from and games that earn one to three stars. A wrong answer is
never the end: children just try again.

## Sign in and keep your stars

Pick a profile, create one (the password is optional), or continue as a guest. Stars, settings,
and the place in each game are saved after every answer. Everything stays on your own computer.
Passwords are stored only as salted hashes. They are a simple lock for shared computers, not
strong security, and a forgotten one cannot be recovered.

## Accessibility

* Works with the screen readers Linda and Orca, and has its own voice when none is running.
* Everything in a picture is also said in words.
* Everything works from the keyboard: **Tab** and **Enter**, **Escape** to go back, **1 to 3**
  to choose an answer, and the **right arrow** for the next card. **F1** is help and **F5**
  repeats the last message.
* Large text to start with, and three high contrast color choices.

## Run or install on NixOS

```bash
nix-build && ./result/bin/sona-kids-education    # or, with flakes: nix run .
bash scripts/install.sh                          # install into your user profile
```

## License

Copyright (C) 2026 Sona Kids Education contributors. Licensed under the GNU General Public
License, version 3 or later. The full text is in `LICENSE`.
