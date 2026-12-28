# Pramaan

## GitHub automatic sync on Windows

This project can automatically commit and push saved changes to the public
Pramaan GitHub repository every 60 seconds while the Windows sync task runs.
The task starts when the configured Windows user signs in. Changes made while
the computer is off are picked up after the next sign-in.

After Git and GitHub CLI are installed, sign in with `gh auth login` and run
`gh auth setup-git`. Initialize the repository and configure its GitHub
`origin` before enabling sync. Git also needs a local author name and email.
The task requires the `main` branch and pushes without force. If a remote
change causes a conflict, resolve it with Git before sync can continue.

To enable or disable the task from this folder, run the corresponding command
in PowerShell.

```powershell
.\github-sync-task.ps1
.\github-sync-task.ps1 -Disable
```

Run `.\sync-github.ps1 -Once` to sync immediately. Sync activity and errors
are recorded in `.git/pramaan-sync.log`. The task stages all non-ignored
changes, including deletions. Review what you save in this folder because
committed files become public. Local databases, environment files and common
credential files are ignored. Keep other secrets outside the project or add
them to `.gitignore` before saving them here.

Pramaan is a local practice app for a first hackathon. A manufacturer creates fictional medicine strips with QR codes. A consumer enters a serial to check the shared record. All names and cities in the demo are fictional.

## Run on your laptop

Open PowerShell in this folder. Use Python 3 with the packages in `requirements.txt`.

```powershell
python -m pip install -r requirements.txt
python seed.py
```

The first command may need internet to install packages. If your hackathon is offline, install them beforehand or use locally available wheels. The apps themselves do not need an external service or API key. The seed command prints sample serials and can safely be run again.

Open two PowerShell windows in this same folder.

```powershell
python -m streamlit run manufacturer.py --server.port 8501
```

```powershell
python -m streamlit run consumer.py --server.port 8502
```

Open `http://localhost:8501` and `http://localhost:8502` in your browser. Keep both terminals open. Press Ctrl+C in each terminal to stop its app.

## Scan a QR

The consumer screen offers a live scanner, a photo scanner and manual ID entry.
The live scanner uses the browser's built-in `BarcodeDetector` when available.
It requires camera permission and a secure context such as `localhost` or HTTPS.
Browser support varies. A phone opening a laptop's plain HTTP Wi-Fi address may
not be allowed to use the live camera. In that case, take a photo with the
phone camera and upload it, or use **Enter ID**.

Photo decoding uses OpenCV on the laptop. Install the updated requirements
before the demo. The photo is sent to your local Streamlit server for decoding.
Live scanning runs in the browser. Neither method calls an online QR service.
After a QR is read, press Verify to record one verification.

## Try the demo

1. In the manufacturer app, choose a sample maker and medicine, enter a new batch number and register a strip.
2. Download its QR image. The QR contains the serial, which is also printed below it.
3. In the consumer app, choose a language and a sample city. Scan the QR, upload its photo, or enter the serial. Press Verify.
4. Open **Demo mode** in the consumer sidebar. Change a batch field or simulate 30 scans, then verify again. Changing a batch affects every strip in that batch. Use a separate batch for this demonstration.

## Use a phone on the same Wi-Fi

Stop the consumer app and start it with the following command. You can do the same for the manufacturer app on port 8501 if needed.

```powershell
python -m streamlit run consumer.py --server.address 0.0.0.0 --server.port 8502
```

Run `ipconfig` on the laptop and find the Wi-Fi adapter's IPv4 address. On the phone, open `http://LAPTOP_IP:8502`, replacing `LAPTOP_IP` with that address. For example, if the laptop shows `192.168.1.20`, open `http://192.168.1.20:8502`.

Both devices must be on the same network. If it does not load, check that the network permits devices to talk to each other and that Windows Firewall allows Python on the private network. Use a trusted network. The app has no login and anyone on the allowed network can use its demo controls.

## How the files fit together

| File | Purpose |
| --- | --- |
| `manufacturer.py` | Register a batch and download strip QR images. |
| `consumer.py` | Verify a serial and run the demo controls. |
| `database.py` | Create and read the shared `pramaan.db` SQLite file. |
| `status.py` | Check the hash, expiry and scan activity in order. |
| `qr_utils.py` | Create a PNG with the serial under the QR. |
| `qr_scanner.py` | Decode QR photos locally with OpenCV. |
| `live_scanner.py`, `live_camera/` | Run the browser's live camera scanner. |
| `scan_languages.py` | Store draft translations for scanner labels. |
| `languages.py` | Store local translations for English and the 22 scheduled languages. |
| `ui.py` | Share page styling and the result card. |
| `seed.py` | Add three fictional makers and six fictional medicines. |
| `tests/` | Test status rules, translations and the screen flow. |

Both apps find `pramaan.db` beside `database.py`, so they share records even if started from different folders. SQLite stores batches, strips and events. A strip's SHA-256 hash covers its serial, medicine, batch, dates and maker. Verification checks for Not found, Changed, Expired, Be careful and Genuine in that order. A known strip gets a verification event and a scan count increment. Unknown serials have no strip to attach an event to.

Be careful appears after more than five scans or when two sample cities are used within one hour. The current scan counts toward the limit. An expiry date remains valid through that date.

## Languages

The sidebar offers English and the 22 scheduled languages. Main form labels and result messages are stored locally. The translations are drafts and should be reviewed by fluent speakers before use with patients. Other Indian languages and scripts are not all covered. Demo controls, validation messages and some Streamlit built-in controls remain in English. Device fonts may affect how scripts appear.

## Tests

```powershell
python -m pytest -q
```

Tests use temporary databases. The screen smoke test uses a small Streamlit stand-in, so also try the two real browser screens during rehearsal.

## Assumptions and limits

- This is a sample-data prototype for new batches and sealed strips. Loose tablets are not covered.
- The simplified version has two apps. Shop receiving and selling, a blockchain ledger, and camera scanning are outside this version.
- Real verification would require participation from manufacturers, shops and other parties. This demo has no identity checks or access control.
- A copied QR can trigger unusual scan warnings, but copying cannot be fully prevented. A Genuine result means the stored details match the local hash and checks. It does not establish that a physical medicine is safe or genuine.
- Anyone who can edit the database can also recompute hashes. This is not a production security system.
- Use only fictional data. Do not enter patient information or real medicine details.
