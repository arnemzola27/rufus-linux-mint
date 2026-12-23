# Rufus-Linux (Unofficial Linux Mint / Ubuntu Port)

A native **GTK3** USB boot creator for **Linux Mint** and **Ubuntu**, modeled on the workflow and layout of **Rufus 4.16.2445**.

> **Disclaimer:** This is an independent, unofficial Linux implementation inspired by [Rufus](https://rufus.ie) by Pete Batard / Akeo Consulting. It uses a native Linux backend (`lsblk`, `parted`, `dd`, `wimlib`) rather than Windows APIs.

## Features
- **Native GTK3 Interface:** Clean, familiar Rufus-style layout built for Linux Mint (Cinnamon, MATE, Xfce).
- **Safe USB Filtering:** Automatically detects removable USB drives via `lsblk` to prevent accidental internal disk formatting.
- **Hybrid Linux & Utility ISOs:** Direct block-level writing (`dd` mode) for Linux Mint, Ubuntu, Arch, and recovery ISOs.
- **Windows 10/11 ISO Support:** Partitions (`GPT` / `MBR`), formats (`FAT32`, `NTFS`, `ext4`), and automatically splits `install.wim` > 4 GB using `wimlib-imagex` for FAT32 UEFI compatibility.
- **Native Privilege Elevation:** Uses `pkexec` only when flashing starts.

## Installation (`.deb` Package)
Download `rufus-linux_4.16.2445_all.deb` from the **Releases** tab and double-click it to install via GDebi, or run:

```bash
sudo apt install ./rufus-linux_4.16.2445_all.deb
```

Launch from your Start Menu (**System -> Rufus 4.16 (Linux Mint)**) or run `rufus-linux` in your terminal.

## License
Licensed under the **GNU General Public License v3.0 (GPLv3)** in alignment with upstream Rufus.
