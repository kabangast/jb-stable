# JB Stable 2.3

A simple offline PS5 jailbreak app. It is a modified version of [ElNino](https://github.com/BreadJS/elnino) with a clean screen: a progress bar, then "Jailbreak successful" or "Jailbreak failed".

Tested on one PS5 on firmware **14.40** only. The page also carries upstream's files for 14.00, 14.10, 14.20, 14.22, 14.23 and 14.42; those are untested here. Use at your own risk.

## Install

Your PS5 must already be jailbroken once, with an ELF loader on port 9021 and Payload Manager saved as `/data/elnino_autoloader/autoload.elf`.

1. Send `JB-Stable-2.3-installer.elf` to port 9021 of your PS5.
2. Wait for the message "JB Stable 2.3 is installed".

## Use

1. Turn the PS5 fully off, wait 1 minute, and turn it on.
2. Open **JB Stable 2.3** and don't press anything. It takes about 1 minute, and the screen stands still during that time.
3. Payload Manager opens by itself.

If it fails, turn the PS5 fully off and try again. Don't clear the browser's website data: that removes the app's saved files.

## Build

`PS5_PAYLOAD_SDK=/path/to/sdk PYTHON=python3 ./build.sh` (needs `pip install ziglang` and the [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk)). `upstream/` holds ElNino's files; `tools/make.py` applies the changes.

SHA-256 of the installer: `d216ab89843561791a0dbcd03d9d0976a85a3d82d13a5061ee98c9569c474bf8`

## Credits and license

ElNino by BreadJS, Ascend and GK1899, with thanks from its authors to SSN (Jaden Miller), TFujiwara, discodrew and the UnknownLabs community. Import lookup fix by nnnextra ([ElNino PR 100](https://github.com/BreadJS/elnino/pull/100)). Offline autoload idea by eymenhuda. `elfldr.elf` comes with ElNino and is from [ps5-payload-dev](https://github.com/ps5-payload-dev/elfldr).

GPL-3.0, see [LICENSE](LICENSE). Changed in December 2026: new screen, retry, offline install, system message.
