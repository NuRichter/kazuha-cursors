<img src="media/title.webp" width="100%" alt="Six small Kazuhas standing on the word KAZUHA. One plays a leaf flute, one sips tea, one reads, one wears a big hat, and the Wanderer peeks in beside another.">

An animated mouse pointer set starring Kaedehara Kazuha, the wandering samurai from Inazuma. There are sixteen of him, one for every job your pointer does. He sips matcha while things load, writes you a haiku when you pick up a pen, and goes a little pink whenever the Wanderer shows up.

**Get it for [Windows](#windows), [Linux](#linux) or [macOS](#macos).** It is free, and removing it brings your old pointer back.

<img src="media/story.webp" width="100%" alt="The pointer types a message to the Wanderer that says Walk with me tonight, and sends it. He dozes off while it loads. The Wanderer replies fine, Kazuha twirls a maple leaf in delight, and a gust of leaves and hearts blows the window away.">

## Meet the sixteen

<table>
<tr>
<td align="center" valign="top" width="25%"><img src="media/poses/normal.webp" width="180" alt="Smiling while a maple leaf lands on his hair, next to an arrow"><br><b>Normal</b><br>A leaf lands on his ahoge. He winks at it.</td>
<td align="center" valign="top" width="25%"><img src="media/poses/help.webp" width="180" alt="A hand cupped to his ear, next to a question mark"><br><b>Help</b><br>Asks the wind. The wind always knows.</td>
<td align="center" valign="top" width="25%"><img src="media/poses/working.webp" width="180" alt="Sipping from a bowl of matcha, next to a loading ring"><br><b>Working</b><br>A bowl of matcha while you wait.</td>
<td align="center" valign="top" width="25%"><img src="media/poses/busy.webp" width="180" alt="Asleep on a stone under a big maple leaf, dreaming of a hat, next to an hourglass"><br><b>Busy</b><br>Asleep under a maple leaf. Dreaming of a certain hat.</td>
</tr>
<tr>
<td align="center" valign="top"><img src="media/poses/precision.webp" width="180" alt="Drawing his sword as a falling leaf splits in two, next to a crosshair"><br><b>Precision</b><br>One quiet draw. The leaf never saw it coming.</td>
<td align="center" valign="top"><img src="media/poses/text.webp" width="180" alt="Reading a book of poems, next to a text cursor"><br><b>Text</b><br>Reads poems. Hides behind the book when you look.</td>
<td align="center" valign="top"><img src="media/poses/handwriting.webp" width="180" alt="Writing on a paper strip with a brush, next to a pen"><br><b>Handwriting</b><br>Writes a haiku and signs it with a tiny heart.</td>
<td align="center" valign="top"><img src="media/poses/unavailable.webp" width="180" alt="Eyes shut, shaking his head with a shy smile, next to a no entry sign"><br><b>Unavailable</b><br>The most polite no you will ever get.</td>
</tr>
<tr>
<td align="center" valign="top"><img src="media/poses/vertical.webp" width="180" alt="Floating up and down, next to an up and down arrow"><br><b>Vertical resize</b><br>Rides a soft updraft, up and down.</td>
<td align="center" valign="top"><img src="media/poses/horizontal.webp" width="180" alt="Strolling on the spot, next to a left and right arrow"><br><b>Horizontal resize</b><br>A slow stroll that goes nowhere at all.</td>
<td align="center" valign="top"><img src="media/poses/diagonal1.webp" width="180" alt="Sitting with his back turned and glancing over his shoulder, next to a diagonal arrow"><br><b>Diagonal resize</b><br>Back turned, but he knows you are there.</td>
<td align="center" valign="top"><img src="media/poses/diagonal2.webp" width="180" alt="Sitting on a rock playing a leaf like a flute, next to the other diagonal arrow"><br><b>Other diagonal</b><br>Plays a leaf like a flute.</td>
</tr>
<tr>
<td align="center" valign="top"><img src="media/poses/move.webp" width="180" alt="Sitting cross legged in a ring of wind and leaves, next to four arrows"><br><b>Move</b><br>Lets the wind carry him. Peeks to check on you.</td>
<td align="center" valign="top"><img src="media/poses/alternate.webp" width="180" alt="Holding a maple leaf up to the light, next to an arrow"><br><b>Alternate</b><br>Holds a maple leaf up to the sun.</td>
<td align="center" valign="top"><img src="media/poses/link.webp" width="180" alt="Hands on his cheeks and a heart shaped ahoge while the Wanderer peeks in, next to an arrow"><br><b>Link</b><br>The Wanderer showed up. That is the whole story.</td>
<td align="center" valign="top"><img src="media/poses/extra.webp" width="180" alt="Wearing a big hat that slides over his eyes, next to an arrow"><br><b>Extra</b><br>Borrowed the Wanderer's hat. It does not fit.</td>
</tr>
</table>

## Windows

<img src="media/poses/link.webp" align="right" width="130" alt="">

For Windows 10 and 11. You do not need to be an administrator.

1. Download [Kazuha-Windows.zip](https://github.com/NuRichter/kazuha-cursors/releases/latest/download/Kazuha-Windows.zip).
2. Right click the file and choose **Extract All**.
3. Open the new folder and double click **Install**.

A small black window opens and says **Done**. Your pointer has already changed, so there is nothing to restart.

If a blue box says "Windows protected your PC", click **More info**, then **Run anyway**. Windows shows it for files that few people have downloaded so far. Curious what it does? Everything is in `cursors\setup.ps1`, and you can open that in Notepad.

**Make him bigger or smaller.** Open Settings, then Accessibility, then Mouse pointer and touch, and move the Size slider. On Windows 10 it is under Ease of Access, then Mouse pointer.

**Go back to your old pointer.** Double click **Uninstall** in the same folder. If you deleted the folder, download it again and do the same.

<details>
<summary>I would rather paste one line</summary>

Open the Start menu, type `powershell`, press Enter, and paste this:

```powershell
irm https://raw.githubusercontent.com/NuRichter/kazuha-cursors/main/install.ps1 | iex
```

To undo it later, press the Windows key and R together, paste this, and press Enter:

```text
%LOCALAPPDATA%\Cursors\Kazuha-setup\Kazuha-Windows\Uninstall.cmd
```

</details>

## Linux

<img src="media/poses/text.webp" align="right" width="110" alt="">

Works on GNOME, KDE Plasma, Cinnamon, MATE, Xfce, Hyprland and Sway. You do not need root.

1. Open a terminal.
2. Paste this line and press Enter.

   ```sh
   curl -fsSL https://raw.githubusercontent.com/NuRichter/kazuha-cursors/main/install.sh | sh
   ```

3. When it says **Done**, log out and log back in, so every app picks up the new pointer.

**Make him bigger or smaller.** Run the same line with a size at the end. You can pick 32, 48, 64 or 96.

```sh
curl -fsSL https://raw.githubusercontent.com/NuRichter/kazuha-cursors/main/install.sh | sh -s -- --size 64
```

**Go back to your old pointer.**

```sh
curl -fsSL https://raw.githubusercontent.com/NuRichter/kazuha-cursors/main/install.sh | sh -s -- --remove
```

<details>
<summary>I would rather do it by hand</summary>

1. Download [Kazuha-Linux.tar.xz](https://github.com/NuRichter/kazuha-cursors/releases/latest/download/Kazuha-Linux.tar.xz).
2. Unpack it into `~/.local/share/icons`. Create that folder if you do not have it.
3. Pick **Kazuha** in your pointer settings. On GNOME that is the Tweaks app, under Appearance. On KDE Plasma it is System Settings, under Cursors.

FreeBSD and the other BSDs use the same kind of theme, so these steps should work there too. Nobody has tested it yet.

</details>

## macOS

<img src="media/poses/diagonal1.webp" align="right" width="130" alt="">

macOS has no setting for custom pointers. A free app called Mousecape adds one. These steps are for macOS 14 and newer.

1. Download [Mousecape](https://github.com/sdmj76/Mousecape-swiftUI/releases/latest), unzip it, and drag it into your Applications folder.
2. Open Mousecape. The first time, your Mac will block it, because its maker is not registered with Apple. Close the message, open System Settings, then Privacy & Security, scroll down, and click **Open Anyway**.
3. Download [Kazuha-macOS.zip](https://github.com/NuRichter/kazuha-cursors/releases/latest/download/Kazuha-macOS.zip) and double click it to unzip.
4. Double click **Kazuha.cape**. It opens in Mousecape.
5. Select **Kazuha** in the list and click the checkmark at the top right. A small ring counts to 48. When it is gone, move your mouse and there he is.
6. In Mousecape, open Settings, then General, and turn on **Apply at Login**. Without this your old pointer returns after a restart.

**Make him bigger or smaller.** In Mousecape, open Settings, then General, and move the Cursor Scale slider.

**Go back to your old pointer.** In the menu bar, choose File, then Reset System Cursor.

<details>
<summary>My Mac is older than macOS 14</summary>

Use the [original Mousecape](https://github.com/alexzielenski/Mousecape/releases) and open **Kazuha for older Macs.cape** instead. It is a little less smooth, because that version can only play 24 frames per pointer. Nobody has tested it on an old Mac yet.

</details>

## How big is he?

<img src="media/sizes.webp" width="760" alt="The normal pointer at 32, 48, 64 and 96 pixels, on white and on a dark background">

These are the real sizes. Below 80 pixels the arrow is drawn larger next to him, so you can still see where you are pointing. A thin white edge keeps him visible on dark windows.

Windows starts at 64 and Linux starts at 48. On a Mac he starts at the normal pointer size, which is small, so try the slider.

## If something looks wrong

<img src="media/poses/help.webp" align="right" width="130" alt="">

**Some apps still show the normal pointer.** Close those apps and open them again. A few games and drawing apps bring their own pointers, and no theme can change those.

**He is tiny.** Every system has a size setting. Look for "Make him bigger or smaller" in your section above.

**The pointer went back to normal on Windows.** Choosing another Windows theme also swaps the pointer. Open Settings, Personalization, Themes, Mouse cursor, and pick **Kazuha** from the list.

**The pointer went back to normal on a Mac.** Turn on Apply at Login in Mousecape.

**Something else?** [Tell me about it](https://github.com/NuRichter/kazuha-cursors/issues) and say which system you use.

## Build it yourself

<img src="media/poses/handwriting.webp" align="right" width="130" alt="">

You need Python 3.11 or newer.

```sh
git clone https://github.com/NuRichter/kazuha-cursors
cd kazuha-cursors
pip install -r requirements.txt
python src/build.py
```

After a few minutes the three packages are in `dist`.

He is not a picture that gets bent around. Every frame of him is drawn again from shapes, the way you would draw him by hand, so a sleeve can swing and an eye can blink at any size.

| Where | What |
| --- | --- |
| `src/head.py` | His face, eyes, fringe, red streak, ahoge and ponytail. |
| `src/body.py` | His clothes, sleeves, hands, boots, sword and maple leaves. |
| `src/props.py` | The tea bowl, the book, the brush, the hat, the hearts, and the Wanderer. |
| `src/poses.py` | The acting. One short scene per pose, with hips, chest and head that move on their own, and a ponytail and sleeve that swing after every move. |
| `src/states.py` | Puts the pointer symbol on top and makes it move with him. |
| `src/story.py` | The little film at the top of this page. |
| `src/formats.py` | Writes pointer files for Windows, Linux and macOS. |
| `art` | The pointer symbols, drawn by hand. |
| `tests` | Installs the packages on real systems and checks the result. |

Two things worth knowing if you make your own set:

- **Windows** quietly refuses an animated pointer when any picture inside a frame starts after byte 65535. Nothing tells you why. That is why this set stops at 128 pixels.
- **macOS** plays at most 24 frames per pointer on its own. Mousecape gets around that on newer Macs with Apple silicon, and skips frames on the others. The speed stays the same.

Every pose runs at 20 frames per second and loops without a visible jump, for 1044 frames in total.

### What has been tested

GitHub installs the packages on Windows Server 2022 and 2025, Ubuntu 24.04, Debian 12, Fedora, Arch, macOS 15 and macOS 26. It checks that the system really uses the new pointers. On Windows and Linux it also removes them and checks that the old settings are back. All sixteen pointers were also loaded on a normal Windows 11 computer.

Nobody has tried Windows 10, a running KDE, Hyprland or Sway desktop, a BSD, an Intel Mac or macOS 14 yet. If you have one of those, [tell me how it went](https://github.com/NuRichter/kazuha-cursors/issues).

## Credits

<img src="media/poses/extra.webp" align="right" width="150" alt="">

All works by [NuRichter](https://github.com/NuRichter).

Kaedehara Kazuha and the Wanderer are characters from Genshin Impact by HoYoverse. This is a fan project and has no connection to them.

The code is under the [MIT License](LICENSE). The artwork is free to use and share for anything that is not commercial, as long as you credit NuRichter. The details are in [art/LICENSE](art/LICENSE).

The Wanderer has his own set, if you would like the two of them on the same desk. Get him at [wanderer-cursors](https://github.com/NuRichter/wanderer-cursors). Their friend the bard is at [venti-cursors](https://github.com/NuRichter/venti-cursors).

If you like him, leave a star. He will write you a haiku about it. It will be exactly seventeen syllables.
