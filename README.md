# Sona Kids Education

Learning and games for **blind and sighted children**, on Linux, Android and Windows. The Linux
version uses Python and **GTK 3** and is packaged for **NixOS**. Free software under the **GNU GPL v3 or later**.

## What children learn

* **Letters**: A to Z with words and braille dots, finding letters on the keyboard, first
  letters, alphabet order and braille.
* **Numbers**: 0 to 20, a counting game, finding number keys, before and after, and adding.
* **Shapes**: twelve shapes with big pictures and things to feel at home, riddles, and shapes
  around us.
* **Colors**: eleven colors and what they are like, and mixing colors.
* **Days of the Week** and **Months of the Year**, each in its own section.
* **Sound It Out**: sounding out, rhyming and spelling 48 short words like cat, mat and dog.
* **Nursery Rhymes**: forty Mother Goose and other rhymes to hear and finish.
* **Story Time**: ten picture books, twelve fairy tales and forty nursery rhymes, read by one of four A.I. voices, by
  the voices on your device, or by your screen reader. Characters in the books have their own voices.
* **Animals**, **My Body**, **Weather and Seasons**, and **Opposites**.

Every section but Story Time has three little games for **ages 2 to 5**: Press any key, Find it (pick one of two
pictures), and an easy question game with two answers.

Each part has cards to learn from and games that earn one to three stars. A wrong answer is
never the end: children just try again.

## Sign in and keep your stars

Pick a profile, create one (the password is optional), or continue as a guest. Stars, settings,
and the place in each game are saved after every answer. Everything stays on your own device.
Passwords are stored only as salted hashes. They are a simple lock for shared computers, not
strong security, and a forgotten one cannot be recovered.

## Accessibility

* Works with the screen readers Linda and Orca, and has its own voice when none is running.
* A choice of voices in Settings.
* Everything in a picture is also said in words.
* Everything works from the keyboard: **Tab** and **Enter**, **Escape** to go back, **1 to 3**
  to choose an answer, and the **right arrow** for the next card. **F1** is help and **F5**
  repeats the last message.
* Large text to start with, and three high contrast color choices.
* For children who cannot hear well: every message is also shown on screen, and on Android and
  Windows the newest message stays in view at the bottom of the window.
* On Android the app follows the phone's own text size setting.
* Dots and stars drawn for the eyes are hidden from screen readers, which hear the number instead.

## Run or install on NixOS

```bash
nix-build && ./result/bin/sona-kids-education    # or, with flakes: nix run .
bash scripts/install.sh                          # install into your user profile
```

## Download for Android and Windows

Get these from the Releases page on GitHub:

* **Android 8 or newer**: `SonaKidsEducation.apk`, made for TalkBack. It needs no internet and asks for no permissions.
* **Windows 10 and 11**: `SonaKidsEducation-Setup.exe`, made for NVDA, JAWS and Narrator. It is
  not signed, so Windows may warn you: choose More info, then Run anyway.
  `SonaKidsEducation-Windows.zip` needs no installing: unpack it and start `SonaKidsEducation.exe`.

To build them:

```bash
cd mobile/android && nix-shell sdk.nix --run ./build.sh
nix-shell -p curl unzip zip nsis librsvg imagemagick python3 --run windows/build.sh
```

## Story recordings

The stories were recorded with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an A.I. voice
under the Apache License 2.0. To record them again, see `tools/record_stories.py`.

## License

Copyright (C) 2026 Sona Kids Education contributors. Licensed under the GNU General Public
License, version 3 or later. The full text is in `LICENSE`.
