# KU Leuven Card scanner with API endpoint functionallity
The KU Leuven scanners function as a keyboard emulator. This is not always nice to have when you need to things during the working of this stuff. For this, you can use this as a start point to publish the information to an api endpoint of your choice. This makes it possible to use type a meeting rapport during the attendance scanning of people.

## Requirements
At the moment, the software is only usable on devices that use the unix kernel as base like ubuntu, arch linux, macos (not sure about this one). This because we will make use of the mapping of I/O devices to /dev/input/... by the operation system and grep the input before it is written to our output like our terminal... 

We also make use of UV as the python package manager: [uv webpage](https://github.com/astral-sh/uv). Below i list all requirment in a list

* Linux distro
* UV package manager
* KU Leuven Springcard scanner
  * Client ID
  * Client Secret 
  * Token URL
  * API ENDPOINT
* API capable software (REST POST ENDPOINT)
* Git (for the easy dowload of this software)

## Getting started
When you have all the requirements installed. You can clone this repo
```bash
git clone git@github.com:bram-degroote/card_scanner.git
```
Then go into the repo folder on you device
```bash
cd card_scanner
```
After this you install the dependencies
```bash
uv sync --frozen
```
After this you need to add the .env file with the following lines in the base folder
```env
CLIENT_ID_SCANNER=
CLIENT_SECRET_SCANNER=
TOKEN_URL=
API_ENDPOINT=
KEY_MAP_PATH=./keymaps/azerty.json
ATTENDANCE_API_URL=
PEOPLE_API_URL=
```
Make sure that the KEY_MAP_PATH is the map to the keymaping of you keyboard. If it does exist, you will need to create the mapping yourself. Be kind and add them as an new branch to the repo and request a pull request so others can also use this map.

The previous steps should have created an .venv folder. If this is the case, renavigate to you root user so you can grep device outputs (the main script will be need to run as root).
```bash
sudo su
```
If this is all in order. Then you can run
```bash
.venv/bin/python main.py
```

## Acknowledgement
This project was created with great support of the Wina Webteam [Wina](https://www.wina.be). Also it uses many things from the repo of VSDaan [Stukaartlezer](https://github.com/vsdaan/stukaartlezer).

## Disclaimer
Dit programma is niet goedgekeurd noch ontwikkeld door KULeuven of ICTS, gebruik op eigen verantwoordelijkheid. Support kan via github of per mail.