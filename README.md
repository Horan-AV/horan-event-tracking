# **Meatbag ramble:**

Hello all, I'm James, and I am a AV Tech that wants to make thing work.

While I'm ok with computer stuff, I'm not much of a coder, but I also needed a tool that could do what I need to make my business work, and all the options I could find were really expensive, and I wanted a local verison, so as such I coded this. Well, Vibe-coded, so I guess I coded this in the same way I cook a burger at the drive through at McDonalds. 

While I have spent many hours trying to make this work, I cannot in good conscience make this a product I attempt to profit from, so as such I have decided to make this open source for anyone to use. If for whatever reason you use this software and read this and for some reason you're wanting to chuck me some coppers, that would be greatly appreciated [via this link](https://www.buymeacoffee.com/HoranAV).

The purpose of this software is to keep track of AV equipment rentals using a self hosted server. It has other features which I think are pretty neat, such as a power draw calculator (please take this with a pinch of salt, it is a guess, not a promise) and stage deck calculators, as well as standard invoice and prep features. It is designed as a local network software, but you can use something like Tailscale to make it accessible via the internet to make it useful on site or on the go. I may attempt to get this to function natively in the app.

This is intended for use on a linux server, although it is just a python script, so as long as you know how to install them, do what you like. you can also run it just on a machine if you don't want to have a 24/7 server. Not sure why, but that's your problem, not mine.

Ulitmately I would like to get this to the point where there is minimal AI being used, but I wanted to get the ball rolling.

Please enjoy, contribute if you want, and try not to eat it all at once.

Everything else below is AI generated

# Horan Event Tracking

Prep and event tracking for AV and event hire companies, made by Horan AV. It runs entirely on your own computer or server, on **macOS** or **Linux**, with no account and no subscription. Phones and other computers on your network can use it too.

> **Open source, written with AI.** This project is published under the [MIT licence](LICENSE). Almost all of its code and documentation was written by an AI model, Anthropic's Claude, directed and tested by James Horan (Horan AV). The full details, including which model wrote each version, are in [AI_DISCLOSURE.md](AI_DISCLOSURE.md) and in the app under **Settings → Updates → Change log**.

- **Inventory**: what you own, day rates, replacement values and weights.
- **Units**: track individual units by scanning their existing barcodes, or number them automatically (e.g. K12-001 to K12-010). You can then add, remove or quarantine a specific one without creating new stock items.
- **Brands**: record each item's brand, then search and filter stock by it.
- **Quarantine**: take a unit, or a quantity of bulk stock, out of service with a reason. It stops counting as available until it's returned.
- **Three kinds of stock**: equipment (with power draw in watts or amps), cables (several lengths per cable) and power distribution (sockets and ratings).
- **Sections**: split a job into sections and sub-sections with headings. Power is worked out per section and for the whole sheet.
- **Check out / in**: scan barcodes or tick items off.
- **Use it from any device**: turn on network access, and phones, tablets and other computers on your Wi-Fi can use it with a passcode. The computer it's installed on is the server.
- **Stage decks**: enter a stage size (e.g. 6 × 4m) and it works out the decks, and optional legs, from what's free on the job's dates. Click joints on the plan to add clamps, and it works out the skirts from the perimeter. The prep list includes the stage diagram.
- **Cable runs**: tell it the length you need (e.g. 28m of XLR, 4 runs) and it picks the fewest cables from what's free. Joiners are added where a cable type needs them.
- **Power check**: estimated load, how many supplies of the chosen type a job needs (UK 13A, 16A or 32A CEE, three-phase and more), and whether there are enough sockets of each type.
- **Linked accessories**: link items to a product so they are added automatically with it. For example, a K12 speaker brings 1 × speaker stand, 1 × XLR/IEC loom and 1 × XLR. Accessories scale with the quantity and are reserved for availability.
- **Clients**: contacts and their job history.
- **Jobs and quotes**: build a job from your stock, with labour and sale lines, discounts and VAT.
- **Availability**: a day-by-day grid and live clash warnings while you build a job.
- **Documents**: branded Quotation and Prep list. Print them, or use "Save as PDF" to email them.
  - The prep list nests accessories and cable runs under their item and adds a **Totals to pull** list, so XLRs from speakers and cable runs show as one figure. It also includes the power summary.
- **Zoho Books**: one click on a job creates the invoice in Zoho Books as a draft, for a customer that already exists in Zoho. The dashboard lists returned jobs that are ready to invoice.
- **Vendors and sub-hire**: keep the companies you hire from, mark stock as sub-hired from one of them (or sub-hire extra of kit you own), and every job lists what to order from whom.
- **Images**: add photos to any stock item. The main one shows in Inventory and when adding kit to a job.
- **Your look**: light and dark logos, your own app icon, light and dark mode with your own colours, and your own fonts.
- **Server mode**: run it on a Linux server with no screen (Ubuntu, Debian, Fedora…), and everyone uses it from their own browser.
- **Settings**: company details, Zoho Books, network access, and **update the software** from a file.
- **Import and export**: CSV import that recognises Current RMS export columns, CSV export, a JSON export and a one-click database backup.
- **Requests and change log**: suggest features or report problems in the app and export them as a CSV; every version's changes are in Settings → Updates → Change log, crediting whoever suggested them.

It needs no internet connection and no account. Only the optional Zoho Books button goes online. It uses only Python 3.9+ and SQLite. They come with Bazzite; on a Mac, the installer fetches them with Apple's free developer tools if needed.

## Install on a Mac

Use the installer: **Horan-Event-Tracking-<version>.pkg**.

1. Double-click the `.pkg` file.
2. Click **Continue**, then **Install**, and enter your Mac password when asked (this is normal for anything that installs into Applications).
3. Horan Event Tracking opens in your browser. Next time, open it from Launchpad or Spotlight.

**"Apple could not verify…" message.** The installer isn't signed with an Apple Developer certificate yet, so macOS asks you to confirm it once:

- **macOS 15 (Sequoia) and later:** click **Done**. Then open **System Settings ▸ Privacy & Security**, scroll down, click **Open Anyway** next to the Horan Event Tracking message, and confirm.
- **macOS 14 and earlier:** right-click (or Control-click) the `.pkg`, choose **Open**, then **Open** again.

**First time only.** If your Mac doesn't yet have Apple's free **Command Line Tools**, the app offers to install them. This is a one-off download of about 5–10 minutes. Click **Install Tools**, and open Horan Event Tracking again when it finishes.

Notes:

- A small background helper starts at login. macOS may show a **"Background Items Added"** notification for it.
- **To uninstall,** drag Horan Event Tracking from Applications to the Bin. The background helper removes itself, and your data is kept in your Library folder.
- **To update,** use a newer `.pkg` or the app's own **Settings → Updates → Software update**.
- Your brand font, **Myanmar MN**, comes with macOS. Safari, Chrome and Firefox all work.

| What | Where (Mac) |
| --- | --- |
| App | `/Applications/Horan Event Tracking.app` |
| Your data (database with images and logos, backups) | `~/Library/Application Support/Horan Event Tracking/data` |
| Log | `~/Library/Logs/Horan Event Tracking.log` |

<details><summary>Installing from Terminal instead</summary>

Run `bash install.sh` from the unzipped folder. This puts the app in the Applications folder inside your home folder, with no password needed.
</details>

**Building or signing the installer.** `python3 macos/build_pkg.py` builds the `.pkg`. On a Mac with an Apple Developer ID you can sign it: `--sign "Developer ID Installer: Your Name (TEAMID)"`. Then notarise it with `xcrun notarytool submit … --wait` and `xcrun stapler staple …`, and the "could not verify" step goes away.

## Install on Bazzite (Linux)

1. Extract the zip.
2. Open a terminal (Konsole or Ptyxis) in the extracted folder and run:

   ```bash
   bash install.sh
   ```

3. Open **Horan Event Tracking** from your app menu. It opens in your browser at <http://127.0.0.1:8765>.

Everything installs into your home folder. It does not need `sudo` or `rpm-ostree`, and it survives Bazzite system updates. A small background service starts it at login. Use `bash install.sh --no-service` if you'd rather it only runs when you open it.

| What | Where (Linux) |
| --- | --- |
| App | `~/.local/share/horan-rms/app` |
| Your data (database with images and logos, backups) | `~/.local/share/horan-rms/data` |

## Moving to another computer (e.g. Bazzite → Mac)

1. On the old computer: **Settings → Updates → Your data → Download database backup**.
2. On the new computer, install the app, then use **Settings → Updates → Your data → Restore from backup…** and choose that file.

Everything comes across: stock, units, images, vendors, jobs, clients, settings, logos, app icon, fonts and the Zoho connection. A copy of what was on the new computer is kept in its backups folder first.

## Updating

The easy way is in the app:

1. Go to **Settings → Updates → Software update**.
2. Choose **Install update from file…** and pick the new `.zip`.

Before installing, the app takes three safety steps:

- It checks the file is a genuine Horan Event Tracking release and that it isn't damaged.
- It backs up your database and the current version.
- It installs the new version and restarts itself.

If something isn't right afterwards, use **Roll back to previous version**. Your data stays as it is either way.

Re-running `./install.sh` from a newer zip also works.

**From GitHub.** **Settings → Updates → Software update → Check for updates** looks at the project's GitHub releases:
- If there's a newer version, **Install from GitHub** downloads it and installs it with the same checks, backups and roll back as a file.
- It works on a server too, from any admin's device.
- Set the repository (`owner/name`) in the same card if yours isn't built in.
- Only this check and the optional Zoho Books button go online.

**Automatic updates.** In the same card, choose one of:
- **None.** You check yourself (the default).
- **Check at a set time, and ask me.** Once a day at the time you choose, it looks for a new release. If there is one, admins are asked to install it the next time they open a page.
- **Install automatically at a set time.** Once a day at the time you choose, it installs any new release with the same backups, then restarts. Pick a time nobody is using it, e.g. 03:00.

If the app is off at that time, it runs when it's next started that day. If GitHub can't be reached, it tries again an hour later. The result of the last run shows under the setting.

## Publishing a new version (for maintainers)

1. Change `VERSION = "..."` at the top of `server.py`, e.g. `1.21.1`.
2. Add an entry at the top of `static/changelog.json`. Include the `ai` line saying which AI model (if any) wrote the change. To credit someone's request, list its ID in `fulfils` and add `"credit": "Name · Company"` to the change.
3. Commit, then tag and push: `git tag v1.21.1 && git push && git push --tags`.
4. GitHub Actions (`.github/workflows/release.yml`) then:
   - checks that the tag matches `VERSION`;
   - builds `horan-event-tracking-1.21.1.zip` and the Mac `.pkg`;
   - publishes them as a release, with that version's change log as the notes.

   Every install's **Check for updates** then offers it.

## Settings

Settings is split into tabs:

| Tab | What's in it |
|---|---|
| **Users** | Users, and network access for other devices |
| **Customisation** | Logo & app icon, appearance (light/dark mode, colours, fonts), icons, scan sounds, quote & invoice layout |
| **Company information** | Company details, invoices, money & numbering (VAT), jobs, documents |
| **Electrical** | Power & cable runs |
| **External software** | Zoho Books, and invoice exports for other accounting / MTD software |
| **Updates** | Your details, software update, change log, your data (backups) |

Anyone who isn't an admin only sees **Updates**, with their own details and the change log. The other tabs, software updates and backups are for admins. **Save settings** saves every tab at once, so you can change things on several tabs before saving.

## Your logo, icon, colours and fonts

Everything here is saved with your data, so it's in every backup and shows the same on every device.

**The app's own logo and icon.** Until you add your own, the sidebar and sign-in page show the app's logo (a flight case, in light and dark mode versions), and the app uses the matching flight case icon. These are temporary, and better designs are welcome: open an issue or pull request with your logo. Quotes, invoices and prep lists only ever show a logo you've uploaded; otherwise they show your company name.

**Logos** (Settings → Customisation → Logo & app icon). Add a **light mode logo**, and optionally a **dark mode logo** that reads well on dark backgrounds. PNG, JPG, WebP or SVG all work.
- **Best size:** a wide logo about 3 : 1, e.g. **1200 × 400 px** (at least 600 px wide), or an SVG.
- It's shown up to 200 × 96 px in the sidebar, 220 × 64 px on documents and 160 × 40 px on phones. Settings shows the size of the logo you saved.
- Logos are scaled to fit and never cropped. Empty see-through edges are trimmed off so the logo fills its space.
- For SVG logos, anything drawn outside the file's own drawing area is brought back in, so text sticking out the top isn't cut off.
- **Fit to box** re-does this for a logo you've already saved.
- If part of a PNG reaches the very edge of the file, you'll get a warning. That means it may already be cut off in the file itself; re-export it with some space around it.
- There's no box behind it in the sidebar.
- The sidebar shows the version for the current mode. Printed quotes and prep lists always use the light one.

**App icon.** Choose a square image, at least 512 × 512. It's used for:
- the browser tab;
- a phone's home screen, using "Add to Home Screen";
- the app menu on Bazzite;
- Finder and the Dock on a Mac.

**Light and dark mode** (Settings → Customisation → Appearance). Choose whether every device follows its own light/dark setting, or is always light or always dark.
- Anyone can switch just their own device with the moon button at the bottom of the sidebar.
- Each mode has its own colours for the background, cards, text, sidebar and sidebar text. Changes preview straight away; press **Save settings** to keep them.
- **Reset** goes back to the standard colours.
- **Brand colours** (Settings → Customisation → Logo & app icon): Primary, Accent and Grey for light mode, and the same for **dark mode**. Dark mode uses the light mode ones until you untick **Same as light mode** and choose its own — e.g. a lighter green that stands out on a dark background. Quotes, invoices and PDFs always use the light mode colours.
- Every colour has a **hex code** box next to its picker. Type or paste a code like `#1f5c3d` (or the short form `#c9a`), or use the picker and the code follows. This works for brand colours, the light and dark mode colours, and room plan shapes.

**Fonts.** Pick a font for text and another for headings. The choices are:
- one of the built-in styles (system, serif, rounded and others);
- a font installed on the computer, typed by name (e.g. *Myanmar MN*);
- your own font file (.woff2, .woff, .ttf or .otf) added with **Add font file…**. Added fonts work on every device and on printed documents.

## Icons, scan sounds and document layouts

All in **Settings → Customisation**.

**Icons.** Change any sidebar icon, and give each stock category an icon.
- Pick one of the built-in icons, or upload your own SVG or PNG.
- Uploaded SVGs are cleaned of anything that could run code.
- Tick **Colour it to match the text** for single-colour icons so they follow light and dark mode. Leave it off to keep a coloured icon's colours.
- Category icons show in the stock list and when adding items to a job.

**Sounds.** Replace the beeps for **Scan successful**, **Warning** and **Scan failed** with your own sound.
- Formats: MP3, WAV, or the open formats Ogg (Vorbis or Opus), FLAC and WebM, up to 2 MB.
- Short clips work best.
- **▶ Test** plays a sound, and **Use the beep** goes back to the standard beep.
- If a browser can't play a file, it beeps instead.

**Quote & invoice layout.** Quotes and invoices can **share one layout** or **each have their own**. Each layout uses one of two methods.
- **Layout options**, with a live preview:
  - logo position (left, centre or right) and size;
  - colour and text size;
  - your own title (e.g. "Estimate"), text under the title, and footer text;
  - which details and columns show: company details, client address, job details, brand, item codes, rate, days, discounts, line totals and subtotals;
  - which of notes, payment details and terms show, and in what order.

  **Preview PDF** shows the exact PDF, and the same layout is used when you print or download.
- **HTML template**: write the document yourself in HTML and CSS, using placeholders such as `{{company.name}}`, `{{client.display}}`, `{{#groups}}…{{/groups}}` and `{{totals.total}}`.
  - The full list is in the editor, and it starts from a copy of the standard design.
  - **Refresh preview** shows it with one of your jobs.
  - Templates are printed, or saved as a PDF, from the browser's print window. Printing an invoice fixes its number and date, just like downloading it.
  - Scripts in a template never run.

The prep list keeps its own layout.

## Barcode labels

**Print barcodes** is on every item's page, and on the Inventory page (under **More**) for everything in the current list (filter by category, brand or search first).

**Every barcode in use** (Inventory → **More**) lists every barcode the system knows — each unit's, each item's own code, and the code that closes a flight case — with what it's on. Search it by code or item.
- **What prints:** a label for each unit's own barcode, and the item code for items counted by quantity, as many copies as you like.
- **Label stock:** A4 sheets (65, 24, 21 or 14 per page, e.g. Avery L7651, L7159, L7160, L7163) or label printer rolls (62 × 29, 57 × 32 or 50 × 25 mm).
- **Part-used sheets:** skip the labels already used.
- **Extras:** add the item name and your company name if you like.
- **No code yet?** If an item has no code or units, **Create a code** gives it one, e.g. `LEMARKGAFF-53`.
- Print at 100% / "Actual size" with no margins. Barcodes are Code 128, which any USB or Bluetooth scanner reads. On the smallest labels, keep codes short.

## Invoices, PDFs and accounting software

**Settings → Company information → Invoices** sets up how invoices are numbered:
- **Invoice number prefix:** invoice numbers are the prefix plus the job number, e.g. `INV-HAV-1001`.
  - **Change one invoice's number:** on the job, **Change** next to *Invoice number* — type your own (e.g. to match an old system), or go back to the number the current rule gives it. Two invoices can't share a number. A number you give before the invoice is issued is kept when it is.
  - **Renumber issued invoices:** changed the prefix? **Renumber issued invoices to this rule…** (under the prefix) shows each invoice's old and new number, then changes them. Any that would clash with another invoice's number are left as they are. Invoices already in Zoho Books keep their old number there until you send them again.
- **Global Payment Terms (Days):** set each invoice's due date.
- A client can have their own **Invoice number prefix** and **Payment terms** (Due on receipt, Net 7 to Net 90, or Due end of next month): edit the client. Theirs are used instead of these. The terms show next to the due date on the invoice, and go into exports and Zoho.
- **Payment details** and **Invoice terms** are printed on every invoice.

**Settings → External software → Accounting software** sets how invoices are exported. Choose QuickBooks Online, Xero, Zoho Books, Sage 50 Accounts, Sage Accounting, or **Other software (generic CSV)**.
- The generic CSV has one row per invoice line, with plain columns: invoice number, dates (DD/MM/YYYY), customer, description, quantity, unit price, net, VAT and gross.
- Use it with FreeAgent, KashFlow, Clear Books, QuickFile or any other accounting / Making Tax Digital software whose importer lets you match columns.

**One job.** Open the job and click **Invoice** under Documents:
- **Download PDF** saves the invoice as a PDF file. Quotations have the same button.
- **Export for Xero** (or whichever software you chose) saves a file to import.

**Several jobs.** Go to **Jobs → Invoices…**. It ticks jobs that are on hire or returned and not exported yet; change the ticks as you like. Then:
- **Download PDF** gives one PDF with each invoice starting on a new page.
- **Export for…** gives one import file for all of them.
- Tick **Mark finished jobs as Invoiced** to update their status at the same time. Only jobs that are over (returned, or confirmed with their dates past) are changed: a job invoiced before its hire keeps its status, so it stays in your open jobs and keeps its kit reserved (Invoiced jobs don't hold stock). The jobs list tags it **invoiced**.

The invoice number and date are fixed the first time an invoice is downloaded or exported. Jobs → Invoices… shows which jobs were already exported, and to which software.

| Software | Where to import |
| --- | --- |
| QuickBooks Online | Settings ⚙ → Import data → Invoices. Choose D/M/YYYY and VAT exclusive, and turn on custom transaction numbers to keep your invoice numbers. Up to 100 invoices per file. |
| Xero | Business → Invoices → Import, tax exclusive. |
| Zoho Books | Sales → Invoices → ⋯ → Import Invoices (dates are YYYY-MM-DD). Or use the one-click Zoho Books connection below. |
| Sage 50 Accounts | File → Import → Audit Trail Transactions. Each client needs a Sage account: give them an **Accounts reference** (otherwise the first 8 letters of the company name are used). |
| Sage Accounting | Sales → Quick Entries → Import; check the column mapping. |

How the lines are built:
- The job discount is built into each line, because these programs don't accept negative lines. The lines still add up exactly to the job's net.
- Free included accessories aren't billed.
- Items are named **Equipment hire**, **Sales** and **Services** (set those up once in your software), or each item's own name if you choose that.
- VAT codes default to the usual one for each program, e.g. `20.0% S`, `20% (VAT on Income)` or `T1`. Change it in Settings if yours differs.
- Set the sales account / nominal code there too (Xero: 200, Sage: 4000 by default).

## Renaming the app

**Settings → Company information → Company → App name** changes what the app is called everywhere you see it, e.g. "Smith Hire Desk":
- the sidebar, the browser tab, the sign-in page and phones' home screens;
- messages in the app (updates, network access, restarting);
- the app-menu entry on Bazzite/Linux (changed when you save on the computer running the app);
- the "made by" details inside PDF quotes and invoices.

Once renamed, the app's own "Event Tracker" logo and the "Horan AV" credit under the version are hidden too. Upload your own logo to show one. Documents use your company name. On a Mac, the app in Finder and the Dock keeps its original name.

## Invoicing with Zoho Books

### Connect once

Go to **Settings → External software → Zoho Books** and follow the four steps shown there:

1. Pick your Zoho region. It matches the address you sign in at; for example, `books.zoho.eu` means Europe.
2. Open the Zoho API Console, choose **Add Client → Self Client → Create**, and copy the Client ID and Client Secret into the app.
3. On the **Generate Code** tab:
   - Paste the scope the app shows you (there's a Copy button).
   - Set the time duration to 10 minutes.
   - Click **Create**, choose your Zoho Books organisation, and copy the code.
4. Paste the code and click **Connect**.

Then choose your organisation and VAT rate, for example *Standard Rate 20%*, and save.

The connection is stored only on this computer. It is never included in exports. **Disconnect** removes it.

### Quote or invoice a job

On the job, click **Quote in Zoho** or **Invoice in Zoho**. A quote becomes a draft **estimate** in Zoho, numbered with the job number and valid for 30 days, with your quotation terms; an enquiry moves to Quotation. (Connected before version 1.30? Disconnect and connect once more so Zoho lets the app make quotes.)

For an invoice, the app:

- Finds the client among your existing Zoho customers, by email or by company/contact name. **It never creates customers.** If there's no match, you're told to add them in Zoho first, and nothing is created.
- Creates a **draft** invoice. It includes:
  - **the same number as in the app** — the invoice number (the job number, with any invoice prefix). Untick “Give Zoho invoices this app’s invoice number” in Settings to let Zoho number them instead;
  - the client's PO (the job's **Client reference / PO**) as Zoho's **Order Number** — never the job number;
  - the due date and payment terms (the client's own, or your usual ones);
  - one line per item, with days, day rate and any discounts in the description;
  - the job discount, and VAT on every line;
  - the job name, venue and dates in the notes. Zoho applies your usual invoice terms.
- Free included accessories are left off the invoice. Charged accessories are billed.
- Changes the job's status only if you tick **Mark this job as Invoiced (completed)** when sending it. It's unticked each time, because an Invoiced job moves to Completed and stops reserving its kit.

Afterwards the job shows the Zoho invoice number with three buttons:

- **Open in Zoho**: review the invoice and send it to the customer from Zoho.
- **Update invoice** / **Update quote**: if the job changes, this pushes the new lines and totals to the same one in Zoho.
- **Unlink**: forgets the link, for example if you deleted the invoice in Zoho.

If Zoho's total ever differs from the app's, you'll get a warning. That usually means the VAT setting needs checking.

## Units and quarantine

**Units.** Open an item in **Inventory** and give each unit its own barcode in one of two ways:

- **Scan barcodes to track units.** Scan the label already on each unit with a USB or Bluetooth scanner. Each scan adds one unit with that barcode, and you can add a serial number before each scan. Duplicates are rejected, and so is a code another item already uses, with a message saying which item.
- **Number them automatically.** Units are numbered from the item's code, for example `AUD-K12-001`.

After that, you can:

- **scan in more units** with **Scan in units**;
- **re-label one unit** with the scanner button next to it, or click its barcode, scan, and it saves when the scanner presses Enter;
- use **+ Add units** to add more, numbered automatically or with a single barcode you type or scan;
- use **×** to remove a unit that's been sold, lost or written off.

Scan any unit or item code into the **Inventory** search box and press Enter to jump straight to that item.

The owned quantity always matches the unit list. Bulk items like cables can stay as a simple quantity.

**Quarantine.** On a tracked item, press **Quarantine** on the specific unit. On a quantity item, use **Quarantine some…**. Either way, give a reason such as "failed PAT".

Quarantined stock is taken out of availability, so jobs, the availability grid and the dashboard all show the real shortfall. The **Quarantine** page lists everything out of service, with **Return to service** buttons.

## Requests, your details and the change log

**Requests** (in the sidebar) are for ideas, changes and problems:
1. Choose the type (New feature, Change to something, or Problem / bug), give it a title and some details, and click **Add request**.
2. Each request gets an ID: this install's ID plus a number, e.g. `U3BFJR-0001`. The install ID is made once, when it's first installed.
3. **Export requests (CSV)** downloads the open ones, with their IDs, who made them and the version they're on. Send that file in.
4. When an update delivers a request, installing the update moves it to **Done** with the version it arrived in, and it drops off the export.

People can edit or withdraw their own requests; admins can change any.

**Your details** (Settings, optional) are a **Name / alias** and a **Company**. They're added to every request you make. If you fill them in, the change log credits you when your idea is built ("💡 Idea from Jess · Horan AV"). With users, each person has their own details. Without users, they apply to the install.

**Change log** (Settings → Updates → Change log, or click the version number at the bottom of the sidebar) lists everything that changed in every version, from 1.0.0 onwards. It's kept up to date with each new version.

## Users and activity

Add the people who use Horan Event Tracking in **Settings → Users**. Each has a name, a **username** and a **password** (at least 8 characters; a few words together work well).
- The first person you add is an **admin**, and is signed in straight away.
- Once there are users, everyone signs in with their **username** and password. This applies on the main computer and on phones and other devices on the network. Other devices then don't need the shared network passcode.
- **Usernames** are letters, numbers, dots, dashes or underscores, e.g. `sam.jones`, and capitals don't matter. Leave the box blank when adding someone and one is made from their name. Admins can change it with **Edit**; everyone can see their own under **Settings → Updates → Your details**.
- **People added before version 1.32** choose their own username. Until they do, they sign in by typing their **name** in the Username box, as before (the sign-in page says so). Once they're in, the app asks them to choose one, with a suggestion made from their name ready to keep or change — and asks again each time the app opens until they have. Someone still signed in on a device is asked as soon as they open the app. After that, only the username works. **Settings → Users** marks who hasn't chosen yet.
- Tick **Remember my username on this device** when signing in, and next time it's filled in so you only type your password. Untick it to forget it. The sign-in page doesn't list anyone's names.
- **Admins** can change settings, logos, network access, Zoho Books and software updates, and add, edit or disable users. Everyone else can do everything else: jobs, stock, scanning, clients and vendors.
- **Switch user** at the bottom of the sidebar signs out so someone else can sign in. Disabling someone signs them out everywhere and keeps their history.
- **Remove user** (under **Edit**) takes someone off for good. Their name stays on everything they did — Activity, jobs and scans — and they're signed out everywhere. You can't remove yourself or the last admin.
- **Locked out?** On the computer running it, run `horan-rms reset-password username --admin` (on a Mac: `python3 ~/Library/Application\ Support/Horan\ Event\ Tracking/app/server.py --reset-password username --admin`). Their name works too. `horan-rms users` lists everyone's usernames.

**Activity** (in the sidebar) records who did what, newest first, and can be filtered by person, by kind or by searching. It covers:
- creating jobs and changing their status;
- adding, changing or removing items;
- every scan or tick out and in;
- stock edits, units and quarantine;
- clients, vendors, settings and sign-ins.

The same history shows elsewhere too:
- Each job and stock item has its own **History** card.
- The job details show who created it, and each line shows the initials of whoever added it.
- On the check-out and check-in screens, each line shows who checked it, and hovering over a scanned unit shows who scanned it and when.

Without users, everything works as before, and changes are recorded as "This computer".

## Vendors and sub-hire

**Vendors** (in the sidebar) are the companies you hire kit in from. Each one has its contact, phone, email, website, your account number with them, an address and notes.

**Sub-hire stock** is kit you don't own but hire in when a job needs it. To add some, do either of these:
- Open a vendor and click **Add sub-hire item**.
- On any equipment or power item, tick **Not owned** and choose the vendor in **Sub-hire from**. You can also create a new vendor right there.

Add **their price per day** to see your margin and the cost of each order.

- Sub-hire items never show as short. In Inventory and the job's equipment search they're tagged **Sub-hire · vendor name**.
- Each job has a **Sub-hire to order** card, grouped by vendor with quantities and an estimated cost.
- The prep list marks sub-hire lines and adds a **Sub-hire — order in** table with In and Back tick boxes.
- A vendor's page lists their items and every upcoming job that uses their kit.

**Sub-hired units in your stock.** When you hire kit in for a while (a week, a season, or until you send it back), add it to the item's **Units** card. Under **Sub-hired units**, click **+ Add sub-hire units** and fill in:
- who it's from;
- when it arrives and goes back (both optional);
- their barcodes, scanned one per line, or just how many (numbered e.g. AUD-K12-SH-001).

How they behave:
- They sit alongside your own units, but they're not counted as owned. The card header reads e.g. **2 owned · 2 usable · +4 sub-hired**.
- Any job on those dates can use them. Availability, the availability grid and the dashboard count them only on the days you have them.
- Their barcodes scan for check out / in like your own.
- Inventory shows **+4 sub** next to the owned count.
- **Edit** changes the dates or vendor. **×** removes one when it goes back, and **Remove ended hires** clears out finished ones. Removing them never changes what you own.

**Sub-hiring extra of something you own.** Say you own 2 K12s but a job needs 6. On the job, the K12 line shows **Short** with a **Sub-hire** button. Choose how many to hire in (4), who from, and optionally what they charge per day. The line then reads **+4 sub-hire · vendor**:
- The 4 don't use your own stock, so the shortage clears and other jobs aren't affected.
- The 4 appear in **Sub-hire to order** (marked "on top of your own"), on the prep list as **4 SUB-HIRED**, and on the vendor's page.
- Your price to the client doesn't change.
- Click the badge to change the number or vendor, or to **Stop sub-hiring**.

It works on linked items and package contents too.

To have it offered automatically, set **Sub-hire from** (and their price) on the stock item. Leave **Not owned** unticked, since you own some. When you add more than you have free, the "Not enough free" window then offers **Sub-hire the extra** alongside any suitable alternatives. A job's shortage never counts more than it needs from your own stock.

## Images on stock

Open a stock item and drop photos onto **Images**, or click to choose them. You can add up to 20 per item.
- They're resized to a sensible size as they're added.
- The first is the **main** image; use **Make main** to change it. It shows as a thumbnail in Inventory and when adding kit to a job.
- Click an image to see it full size.

## Kinds of stock

Inventory is split into three tabs, each with only the fields that matter to it. Every item can also have a **Brand** (e.g. QSC, Shure). The brand shows next to the name, can be searched, and has its own **Brand** filter. It also comes in from Current RMS CSV imports when there's a brand or manufacturer column.


| Kind | What you record |
| --- | --- |
| **Equipment** | Quantity or individual units, rates and weight, plus details for its **kind** (see below). |
| **Cables** | One cable item (e.g. "XLR Cable") with **several lengths**, each with its own quantity, code and rate. Tick **power cable / extension** to add its sockets, socket type and rating. |
| **Power distribution** | Fixed distros and boxes without a length: **number of sockets**, socket type, amp rating, and what it plugs into. |
| **Packages** | A set of stock items added to a job together, e.g. "Sennheiser 4-way RF rack". See below. |

**Packages.** Under **Inventory → Packages**, add a package, then add the items in it with how many of each per package. Find each one by typing its name and picking from the suggestions (the package's own category comes first), or browse by category and subcategory.
- Each item brings its linked items as usual, shown as a tree under it. **Untick** any this package doesn't need, and they're left out every time the package goes on a job. For example, untick the receiver PSUs when the rack runs off its own power distro, so you don't have to delete them from the prep sheet each time.
- Give the package a **price per day** to charge one price for everything in it, or leave it at 0 to charge each item at its own rate.
- **What the client sees:** with a package price, tick **On quote & invoice** next to the items the client should see. On quotes, invoices and PDFs the package is one line with those items listed under it, e.g. *SQ5 Package* then *1 x Allen & Heath AR2412*, *2 x IEC to 13a*. Unticked items stay off their documents (they're still on the prep list). Ticks take effect straight away, on jobs the package is already on too.
- On a job the package is one line with its contents underneath ("in package"). Changing the number of packages scales everything inside it.
- Availability, shortages and check out / in work item by item, so a package can never be short itself.

**Sizes.** Equipment and power items have an optional **Size** (width × depth × height) and a **shape** (box or round). These are used by the room planner. The **cm / mm** switch next to **Size** changes the units you type and see. Each device remembers its choice, and sizes are converted, so nothing is lost when you switch.

**Subcategories.** Give items a **Subcategory** under their category, e.g. **Lighting › IP rated**, **Lighting › Wash** or **Lighting › Hybrid**:
- Inventory and the availability grid group items by category, then subcategory.
- The category filter lists each subcategory under its category, so you can pick all lighting or just the IP-rated fixtures.
- Subcategories are included in search, on the job's equipment search, on the prep list, and in CSV import (a `Subcategory` or `Sub group` column) and export.

**Rename and arrange categories.** Open **Inventory → More → Rename & arrange categories**, or press the ✎ on a category's header in the Inventory list:
- Type a new name and press Enter to rename a category or subcategory on every item, archived ones too. Renaming to a name that already exists merges the two (you're asked first).
- Drag a category onto another to put it inside as a subcategory. Its own subcategories become "Name - Subcategory".
- **Move…** does the same without dragging (handy on a phone), moves a subcategory to another category, or makes it a main category.

**Folding categories.** The Inventory list shows one line per category with how many items are in it. Click a category (or subcategory) to open or close it, or use **Expand all** / **Collapse all**. Each device remembers which are open. Searching, or picking a category or brand, shows everything that matches.

**Kinds of equipment.** When adding or editing equipment, first choose **what kind of item it is**. Only the details that matter for that kind are shown:

| Kind | Extra details |
| --- | --- |
| **Powered equipment** (speakers, lighting, video, mixers) | **Plugs in** tick and power draw |
| **Stand, truss or rigging** | **Height** (fixed, adjustable with a lowest and highest height, or stepped heights, e.g. 1.2, 1.6, 2.0 m) and **maximum load** in kg |
| **Stage deck** | Deck width and depth, for the stage calculator |
| **Stage skirt** | Length, height, style and colour |
| **Staging accessory** (legs, clamps, steps) and **Other** (cases, drape, furniture) | Nothing extra |

Stock from older versions is sorted into kinds automatically, e.g. a deck size makes it a stage deck and a power draw makes it powered. Change any that are wrong by editing the item.

**Suitable alternatives.** On a stock item's page, add the items that can stand in for it, e.g. a K10 for a K12. **Both ways** also lists it the other way round. When you add something to a job and there aren't enough free, its alternatives are offered with how many of each are free. Choose one and how many, then press the **Swap** button to confirm. **Keep as it is** leaves the job unchanged. Nothing is ever swapped without you confirming. Short lines on a job also get an **Alternatives** button. This covers linked items and what's inside packages too. If the stands linked to a speaker, or the PSUs in a package, are short, you're offered the alternatives for those, one at a time (**Skip the rest** stops asking). A swapped linked item stays under its parent and keeps following its quantity, and stays included if it was included. Swapping inside a package only changes that job, not the package itself. Parts a stage or cable run adds for itself (legs, clamps, skirts) are changed on the stage instead.

**Power draw.** Enter watts *or* amps and the other is worked out at your mains voltage (Settings → Electrical).

**Plugs in.** Tick this for anything that needs a mains socket. Every ticked item counts as one socket when a job works out how many extension leads it needs, even if you don't know its wattage. You'll get a warning that the load may be higher.

**Power cables.** Extension leads and power cables are cables with lengths, so they work in cable runs. In a run of extensions, only the sockets on the **last** cable count as free, because each earlier one powers the next.

**Cables.** When you add a cable, you can type its lengths straight away, e.g. `3m × 20, 5m × 20, 10m × 40`. On the cable's page you can:

- add more lengths (adding an existing length adds to its quantity);
- edit each length's owned quantity, code and rate in place;
- quarantine some of a length;
- remove a length.

Upgrading from 1.3 merges your separate XLR, HDMI and other cables into one cable item per type automatically.

## Barcoded cables

Cables can have individual barcodes, one per cable, while staying grouped by length under one cable item (e.g. XLR Cable → 3m, 5m, 10m). On the cable's page, click **Show barcodes**. The barcode lists stay hidden until you do. Then, for each length:
- **Scan in 10m cables** scans the labels already on them, one per scan.
- **Number all 40** gives every cable of that length a numbered barcode, which you can scan over later.
- Each barcode can be edited, quarantined (⚠) or removed (×).

Once a length has barcodes, its owned quantity is the number of barcodes, and the cable's total follows. Scanning a cable's barcode at check-out ticks that exact cable, and the Scan page and Inventory search find it too. Lengths without barcodes stay counted as a quantity.

## Cable runs

1. Give each cable a **cable type**, and set **To extend it, join with** if it needs a joiner, e.g. an HDMI barrel. A joiner that is itself a cable adds its length; a connector block doesn't.
2. On a job, use **+ Cable run**, or type e.g. `xlr 28m` in the Add equipment box.

Each run uses the lengths free on the job's dates. It weighs spare cable against the number of joins, so you get a sensible mix rather than a pile of short cables or a lot of waste. For example, 24m from 3m and 10m cables gives **2 × 10m + 2 × 3m** (2m spare).

In the cable-run window, choose how much a join matters:

- **Less excess cable**: one join is worth about 1m of spare. With 3, 5, 10 and 20m stock, 28m gives 1 × 20m + 1 × 5m + 1 × 3m (exact).
- **Fewer joins**: one join is worth about 3m of spare. The same 28m gives 1 × 20m + 1 × 10m (2m spare).

Set the default in **Settings → Electrical → Power & cable runs**. You can still switch for each run.

## Stage decks

1. In **Inventory**, open each deck item, e.g. "Stage Deck 2m × 1m", and fill in **Deck width** and **Deck depth**.
2. On a job, click **+ Stage**, or type e.g. `stage 6x4` in the Add equipment box.
3. Enter the width, depth and how many identical stages you need. Choose which deck sizes to use and, optionally, the **legs** and how many per deck. The height is just a label, e.g. "40cm".

It works out the layout using the **fewest decks**, only from decks free on the job's dates. If you're short of one size, it fills that part with your other sizes. You see a **plan of the layout** before adding it.

- If the size can't be built exactly from your decks, it tells you the nearest size it can build. For example, 7 × 3.5m from 2×1 and 1×1 decks becomes 7 × 4m.
- The stage appears on the job as one line with its decks and legs underneath. Changing the number of stages scales everything.
- Anything linked to a deck in Inventory is added too.

### Clamps and skirts

- **Bolts and nuts instead of clamps:** if your decks bolt together, choose **Joined with: Bolts and nuts** when adding the stage or in its plan. Pick the bolt and nut items (anything in Inventory with "bolt", "nut", "washer" or "fixing" in its name) and how many bolts go in each joint. Each joint you pick (the same dots as clamps) adds that many bolts and nuts to the job, and the prep list says so.
- **Clamps:** add a clamp item to stock with "clamp" in its name, e.g. "Stage Deck Clamp". After you add a stage, its plan opens. Every joint between two decks shows as a dot, with one per metre of shared edge. **Click a dot to add a clamp** and click it again to remove it. **Clamp every joint** and **Clear clamps** do them all at once. Each clamp is added to the job's list straight away. You can also tick **Clamp every joint now** when adding the stage.
- **Skirts:** open each skirt item in Inventory and fill in its **Skirt length** (e.g. 3, 2 and 1 for 3m, 2m and 1m skirts). Also fill in its **Skirt height** (cm), **Skirt style** (e.g. Box pleat, Ruched) and **Skirt colour**. If you leave the height blank, it's read from the name, e.g. "Stage Skirt 40cm × 3m".
- When adding a stage or in its plan, choose the skirt's **Height, Style and Colour**. These boxes only offer combinations you actually have in stock. Typing a stage height such as "60cm" picks the matching skirt height for you.
- Choose which sides get a skirt (front, left and right by default). Click a side on the plan or tick it. It works out the pieces for each side from the stage's perimeter, using the fewest pieces and then the least overlap. For example, a 4m side gets 3m + 1m.
- Reopen the plan any time with **plan, clamps & skirts** on the stage's line.
- The **prep list** includes a full-size diagram of each stage, with each clamp as a numbered red dot (the same numbers as in the plan) and skirted sides in gold. It also states the skirt height, colour and style. Next to it is that stage's pull list and the skirt pieces for each side.

## Sections and headings

On a job, **+ Section** adds a heading, e.g. *Main stage* or *Breakout room 2*, with an optional note underneath. Each section's **+ Sub-section** adds one level below, e.g. *Stage left PA*.

- **Add here** on a section (or the **Add to** box) sends new equipment and cable runs into it.
- **⇅** on a line moves it to another section. Its accessories and run cables move with it.
- ✎ edits a heading, ↑ ↓ reorder sections, and × removes a section without removing its equipment.

**Power per section.** Every section and sub-section shows its own power draw, amps, supplies needed and sockets. A section's figure includes its sub-sections. The prep list is printed in section order, with the same figures on each heading and a **whole-sheet** power summary at the bottom.

## Hire periods and overdue

Every job shows its **hire period** and **due-back date**, e.g. "13 days hire · due back 13 Dec", on the job and on the quotation, invoice and prep list.

A job goes **Overdue** automatically when kit is still out after its return date. Kit counts as still out if the job is **On hire**, or if items were scanned out and haven't all been scanned back in. For example, a 13-day hire due back on the 13th is overdue on the 14th if the kit isn't back. Overdue shows in these places:
- on the job, with a red banner saying how many days late it is;
- in **Jobs**, with an **Overdue · 2 days** tag and an **Overdue** filter;
- on the dashboard, under **Overdue**;
- stamped on the printed prep list.

To give some grace, set **Settings → Company information → Jobs → Grace period**, e.g. 2 (days). To clear it, check the kit in and set the job to Returned. If the hire was extended, change the end date instead.

## Checking out and in (scanning)

On a job, click **Check out** (or **Check in**):

- **Scan** with a USB or Bluetooth barcode scanner. They type like a keyboard, so just scan into the box. You can also type an asset number or item code and press Enter.
  - An **asset number** ticks that exact unit and lists it under the line.
  - An **item code** ticks one of that item.
  - A beep and colour tell you if the code isn't on the job, was already scanned, is quarantined, or you already have them all.
- **Tick by hand** with **+ / −**, **✓ All**, or **Tick everything**. The page stays where you are, and the scan box stays ready for the next scan.
- **Default or Linked.** The switch above the list changes how it's laid out (each device remembers it). **Default** groups items by category. **Linked** puts each item's accessories straight under it — e.g. a speaker with its stand and cable — and the contents of packages, stages and cable runs under their name, in the job's order. An accessory that's also on the job in its own right stays a line of its own.
- Click × on a scanned asset to undo it.

When everything is checked, you're offered **Mark job as On hire** (out) or **Returned** (in). Progress for both shows on the job page.

- **Free scan.** Tick **Free scan** under the scan box (it's remembered on that device). Anything you scan that isn't on the job is then recorded in its own **Free scan — not on the job** section instead of being refused. There, **Add to job** puts it on the job's equipment list, and **Remove** deletes those scans.
- **Flight cases.** See [Flight cases](#flight-cases) below.
- **Notes.** Every item, including free-scanned ones, has **+ Add a note**, e.g. "lens scratched". Type the note and press Enter. Notes are saved separately for check out and check in, show who wrote them, and appear in Activity.

## Flight cases

Add them under **Inventory → Flight cases**. Each case has an outside size, an inside size (so you know what fits) and an empty weight. Give each case its own barcode under **Units**.

- **Made for an item** (e.g. an SQ5 case for the SQ5). The case becomes a free linked accessory of that item, so it goes on a job with it, shows under it on the prep list and is scanned like any other item.
- **General** (a trunk, a cable case). At **check out**, scanning it asks **Load flight case?**. Everything you scan after that is recorded as packed in it. A banner shows the case being packed, with its item count and weight.
- **Closing a case.** Press **Close case**, or scan the close code. One close code works for every case. It's `CLOSE-CASE` unless you change it under **Settings → Company information → Jobs**, where you can also print it as a barcode label.
- **Identifier and room.** In the **Flight cases** card under check out, give each case an identifier (e.g. "Case 3") and a room. **Pack into it** carries on packing a closed case, and **Unload** forgets the case (its items stay checked out).
- **Weight.** Each case shows its packed weight: the empty case plus everything in it.
- **Prep list.** Packed cases are listed at the bottom, with identifier, room, contents and weight. The total weight adds the general cases' own weight.

## Return on investment and day rates

Every equipment, power and flight case item has a **Return on investment** card on its page. For kit you haven't bought yet, use **Inventory → More → ROI calculator**.

**What it's earned** (for items in stock). This comes from confirmed, on-hire, returned and invoiced jobs:
- revenue and unit-days out over the last 12 months, and since its first hire;
- how much of its purchase price it has earned back;
- the average discount given;
- firm bookings that haven't started yet.

**The calculator.** Change any of these and the results update straight away:
- purchase price, units and day rate;
- hire days a year per unit;
- average discount;
- running costs a year (servicing, PAT, insurance);
- useful life;
- how soon you want it to pay back.

Hire days are filled in from the item's history once it has 3 or more hires. Otherwise it starts at a guess of 40 for you to change.

It shows:
- revenue and profit a year;
- how long it takes to pay for itself;
- the return over its life;
- how many hire days a year it needs to break even.

**Suggested day rate.** Three suggestions, each with a **Use** button:
- **Pays back in your target time**, at the hire days and discount you entered. You're warned if that's far above the usual range.
- **Like your other stock**: the median day rate as a share of purchase price for your items in the same category, or across all your stock.
- **Rule of thumb**: about 3–5% of the purchase price per day. This is a starting point only, so check what others charge locally.

On an item's page, **Save as the day rate** updates its rate for new quotes. Quotes already made keep their prices.

## Client job numbers

A client can have their own job number prefix and count. Edit the client and fill in **Job number prefix** (e.g. `ACME-`) and, if you like, **Their next job number**. Their new jobs are then numbered ACME-1, ACME-2… and everyone else's keep your usual numbering. A job keeps its number if you change its client later.

**Number by date.** Jobs are numbered in the order you add them, so a job added later for an earlier date gets a higher number. **Jobs & quotes → Number by date…** puts them back in date order: the jobs that haven't been invoiced yet swap their numbers so the earliest has the lowest — e.g. January `-1`, May `-2`, then an April job added later (`-3`) become January `-1`, April `-2`, May `-3`. Invoiced jobs keep their numbers, no numbers are skipped, and new jobs carry on as before. Each series (your numbering, and each client's own prefix) is done on its own; you see every change first and choose which to do. Quotes already sent keep the old number, and a quote in Zoho changes when you send it again.

## Terms of hire

On a job, **Documents → Terms of hire** prints your terms for that job, with the client's name, the job's name, number, dates (and times) and venue filled in, and lines for both sides to sign. Write your terms once in **Settings → Company information → Documents → Terms of hire sheet**; these are filled in for each job: `{client}` `{company}` `{contact}` `{job_name}` `{job_number}` `{dates}` `{start}` `{end}` `{venue}` `{reference}` `{your_company}` `{today}`. The app comes with a short example — have your own terms checked by an adviser.

## Patch: lighting and audio

A job has two patches, each with its own sheet to print: **Documents → Lighting patch** and **Documents → Audio patch** (or the **DMX** / **RF** tag on a line). The **Lighting / Audio** buttons at the top switch between them.

**In Inventory**, say whether an item is **audio, lighting or neither** (Edit → *Is it audio or lighting?*). Only what matters for it is shown: audio has *Wireless* and *Radio band*, and a desk or stage box its **Inputs & outputs** card; lighting has its **DMX channel modes** card on its page — each mode's name and how many channels it uses (e.g. Standard 16, Extended 24). The first mode is the one a light gets when it's added to a patch.

**The lighting patch:**
- **+ Add lights:** choose the light, how many, its channel mode, the universe and (if you like) the address to start from, and a label (e.g. "Wash" numbers them Wash 1, Wash 2…). They're given the next free addresses in that universe, in order, each taking its mode's channels. If the universe runs out of room you're asked whether to put the rest in the next universe with room, add them without an address, or cancel.
- **Change anything:** type a different universe or address, or change a light's **Mode** (each light has its own, if the fixture has more than one). If that makes it overlap another light — or run past 512 — you're asked whether to use the next free address, move it to another universe, or keep it there (it's then flagged).
- **On the prep list:** lights you add that aren't already on the job are added to it when you save, on a line marked **from the lighting patch** that follows the patch. Lights already on the job show on the patch by themselves; if more are added to the job later, the patch offers to **Patch** them.
- **Auto-address** gives every light without an address the next free one; **Sort by address** puts the list in order.
- **Radio frequencies (audio patch):** tick **Wireless** on radio mics, in-ears and transmitters in Inventory (and add their **Radio band**, e.g. `K51 606–670 MHz`). Each unit gets a frequency in MHz and a label. The same frequency twice, two closer than 300 kHz, or one outside the band is flagged. It doesn't work out intermodulation — use your manufacturer's tools for that.
- **Audio inputs and outputs:** a list of channels with the source, scribble strip, mic/DI, stand, analogue box, input, 48V and notes, and the outputs and where they go. **+ Add 8** adds eight channels at a time, numbered on from the last.
  - **Mics and DIs from stock:** start typing in **Mic / DI** and pick from your stock (a ✓ shows it's a stock item). When you save, they go on the job — and so the prep list — as many as the patch uses beyond what's already on the job, on a line marked **from the audio patch** that follows the patch as you change it. They're charged at the item's day rate; change the price on the line if you like.
  - **The desk and stage boxes:** give them **Inputs & outputs** in Inventory (see below), add them to the job, then choose them under **Audio — desk & stage boxes**. Each input then has a list of physical inputs — e.g. Ch 1 = Local 1, Ch 2 = SB1 In 2 — and each output a list of the desk's outputs (Main L/R, Aux, Group, Matrix, FX) and its physical outputs. **Patch in order** gives every line without an input the next free one. An input used twice is flagged, as is having more inputs than the desk has channels.
  - **Analogue stage boxes and multicores:** add one with a name, a label (e.g. "Drum sub") and its number of inputs and outputs. Choose a line's channel in the **Analogue box** column (Drum sub In 3). If the line already has an **Input**, the box channel is plugged into that; if not, choose it in the **Input** column next to it (SB1 In 14) — or in the routing matrix. Taking a line off the box leaves its input as it was. Outputs work the same way: an output line can go out on an analogue box output (Drum sub Out 1, fed from Local out 5). Each channel is plugged in on its own, so they needn't be in order.
  - **Scribble strips:** if the desk has a character limit (set in Inventory), a name too long for it gets a suggested short name in *grey italics* — e.g. "Lead Vocal" → "Ld Vox" for 6 characters. Type over it to use your own; clear it to go back to the suggestion. Names that fit are left blank. The patch sheet prints whichever is used.
  - **Routing matrix:** at the bottom, **Show** opens a grid of lines against inputs (and, under **Outputs**, buses against physical outputs). Click a square to patch it and the lists above change to match; click again to unpatch. A line has one input and a socket one bus, so clicking moves it from wherever it was. For a line on an analogue box, clicking a desk or stage box input plugs that box channel into it (○). **Analogue boxes** shows each analogue box's inputs and outputs against the sockets they plug into.
  - **Columns:** each table has a **Columns** menu to hide what you don't need. It's remembered for you on that device, and the printed patch sheet leaves the same columns out.

**Inputs & outputs (Inventory).** On a mixing desk's or stage box's page, the **Inputs & outputs** card says what it is and lists its sockets: in or out, a name (e.g. "Local", or "In" on a stage box), the type (XLR, stereo line, AES…) and how many. A desk also has its number of input channels, how many characters its scribble strips show, and its number of Aux, Group, Matrix and FX outputs (plus Main L/R). **Start from** fills in a preset — Allen & Heath SQ-5, AR2412 or AB168 — to check against the manual and adjust.
- **Print lighting sheet** / **Print audio sheet** prints that patch: lights sorted by universe and address, with their mode; frequencies in order; and the audio setup, inputs and outputs.

## Calendar feed

**Settings → External software → Calendar feed → Make a calendar link** gives a link your calendar app subscribes to. Each job is an event over its dates (and times); enquiries, quotations and provisional jobs show as tentative. Choose which kinds of job appear. Calendar apps check it every hour or so, so changes appear by themselves.
- **Apple Calendar, Outlook, Thunderbird** on your network: subscribe to the link shown ("From URL" / "Subscribe to calendar").
- **Google Calendar and Teamup** fetch calendars from the internet, so they can't reach your computer directly. With Tailscale set up, press **Publish it with Tailscale**: Tailscale Funnel makes **only the calendar link** public (not the rest of the app). Tailscale may ask you to allow Funnel for this computer the first time. Then add the public link in Google Calendar (Other calendars → + → From URL) or Teamup (Settings → Calendars → Add calendar → iCalendar feed).
- Anyone with the link can see your jobs' names, dates, venues and clients, so share it only with your team. **New link** stops the old one working; **Turn off** stops it altogether.

## Room planner

On a job, click **Room plan** under Documents.

- **Rooms:** set each room's name, width, depth and ceiling height in metres. **+ Room** adds another room, e.g. a breakout space.
- **Adding things:** the left-hand list shows everything on the job with how many are placed so far, e.g. 2/4. You can add:
  - one at a time, by clicking an item;
  - all of them in tidy rows, with **Place everything not yet placed**;
  - stages from the job, at their real size;
  - your own **shapes** (round tables, a bar, an FOH desk).
- **Moving things:** drag in the **top-down** view, with the stage end at the top and the audience at the bottom. Dragging in the **stage view** moves things left and right and up and down, i.e. their height off the floor.
- **Changing one thing:** click it to change its label, size, height off the floor, angle, shape and colour, or to put it **on the stage**, duplicate it or remove it. Keys: arrows nudge it (Shift for 50 cm), R rotates by 15°, Delete removes it.
- **Sizes:** they come from each stock item's **Size**. Items with no size are drawn as 50 cm boxes until you add one, and stage decks use their deck size. Labels that don't fit a shape are shortened to initials, e.g. RMH, and the printed plan has a key.
- **Saving and printing:** the plan saves as you go. **Print** gives a Room plan document with both views for every room. It's also a tab next to Quotation and Prep list.
- **Locked jobs:** if the job is locked, its plan is view-only for everyone except the people who can edit the job.

## Scan page (check in from anywhere, or look up)

**Scan** in the sidebar has a big scan box with two modes:

- **Check in:** scan an item and it's checked back in to the job it went out on, without opening the job.
  - A **unit** goes back to the job it was scanned out on.
  - An **item code** goes back to the job that has some of it out. If several jobs have it out, you pick which one it's coming back from.
  - Each scan shows the job and how many of its items are back, and the screen keeps a list of everything scanned in that session.
- **Look up only:** scan anything to see what it is and where it is, without checking anything in or out. It shows:
  - the unit or code, and any quarantine;
  - which job it's out on, since when and who scanned it;
  - every current and upcoming job it's booked on, with how many are out and back.

## Locking who can edit a job

On a job (once there are users), **Who can edit → Change** lets you choose **Anyone** (the default) or **Only these people**.
- A locked job can only be changed by the people you pick, the person who created it, and admins. That covers its details, status, items, sections, stages and cable runs.
- Everyone else can still see it, print it, and check items out and in. Its editing controls are greyed out for them.

## Power

On each job's **Power** card:

- Choose the venue supply: UK 13A, 16A, 32A or 63A CEE, or three-phase up to 125A.
- It shows the load, the supplies needed at your safe-load % (80% by default), and a comparison of all supply types.
- Sockets: one per powered item, against the sockets on the leads and distros packed.
- Suggestions offer one-click **Add** buttons.

It's a planning aid. Have a competent person check the final power plan.

## Linking accessories

Links **chain**. If a handheld mic brings a receiver, and the receiver brings a 3m XLR and a PSU, then adding handhelds adds all of them, nested on the job and the prep list. Changing the handheld quantity updates every level, and removing it removes them all. Loops (A brings B, B brings A) are blocked.

Linked quantities **round up to whole items**. Set 0.5 receivers per handheld for dual receivers: 3 handhelds gives 2 receivers.


1. Open the item in **Inventory**, for example *QSC K12.2 Speaker*.
2. Under **Linked accessories**, find the item: start typing its name (or brand or code) and pick from the suggestions underneath (↑ ↓ and Enter work too), or click the box to browse. Items in the same category come first — the same subcategory, then the rest of the category — grouped under *Category › Subcategory*. The category list next to it narrows them to one category or subcategory. Enter the quantity *per speaker*, and click **Link**. Repeat for each accessory. **Suitable alternatives** are chosen the same way.
3. Tick **Charge** if the accessory should be billed at its own day rate. Otherwise it's included free.

From then on, adding K12s to a job adds the accessories underneath them automatically:

- Changing the number of K12s updates the accessories to match.
- Removing the K12 line removes its accessories.
- You can still edit or delete an individual accessory line on a job.

Free accessories are hidden on quotations by default and never sent to Zoho. To show them on quotations as "Included", turn this on in **Settings → Company information → Documents**. They always appear on the prep list.

Linking only affects items added to a job *after* you set up the link.

## First steps

1. **Settings**: add your logo, company details, VAT number, terms and payment details.
2. **Inventory**: add items, or **More → Import CSV** from a Current RMS product export. Then link accessories.
3. **New job**: you can also press `N` anywhere. Pick a client and dates (and start and end times if you like), then type in the "Add equipment" box. Each result shows how many are free for those dates and how many accessories are linked. You can also scan (or type) a barcode — a unit's or the item's own code — and press Enter to add that item.
4. Move the job through its statuses: Enquiry → Quotation → Provisional → Confirmed → On hire → Returned → Invoiced.

### How pricing works

- A rental line costs quantity × day rate × days, less any line discount.
- **No charge:** the **£** button on a line keeps it on the quote and invoice but doesn't charge for it — it shows the quantity and **Included** instead of a price. Handy for kit you throw in, e.g. IEMs, a drum loom and spare XLRs on an engineer-only gig. Its day rate is kept (shown crossed out), so pressing **£** again charges for it. No-charge lines aren't in invoice exports or Zoho.
- "Days" defaults to every day of the hire, unless your **day rate rules** say otherwise (below). To charge one job a set number of days, use **Change** next to *Charged days* on the job.
- **Day rate rules** (Settings → Company information → **Day rates**) charge hires by their length. Each rule is for hires of so many days (e.g. 3 to 3, or 7 and longer) and charges them one of three ways: **as … days in all** (a 4–6 day hire charged as 3 days), **each day at … × the day rate** (a 3-day hire at 0.75 a day = 2.25 days), or **… days for each week** (3 days a week; days left over use the other rules, so 10 days = 3 + 3 × 0.75). The first rule that fits is used, and the card shows what 1, 2, 3… 28-day hires come to.
  - **A client** can have rules of their own, or be charged every day: **Day rates → Change** on their page. Their jobs use them instead of yours.
  - **A job** can have its own too — rules, every day, or a set number of days — from **Change** next to *Charged days*. The job page says which rule set the days.
  - Once a job's invoice is issued it keeps the rules it was charged under, so changing your rules later doesn't change old invoices.
- Labour/service lines and sale lines cost quantity × price.
- The job discount comes off the subtotal, then VAT is added. Add it with **Add discount** under the job's **Totals**: a percentage, or a fixed amount (never more than the job). Change or remove it with the same button.
- **Not VAT registered?** Untick **VAT registered** in Settings → Company information → Money & numbering. No VAT is added or shown on jobs, quotes, invoices, PDFs or Zoho invoices, accounting exports use the program's "No VAT" code, and your VAT number is left off documents. Ticking it again brings VAT back for every job, at your VAT rate.

### How availability works

| Job status | Effect on stock |
| --- | --- |
| Confirmed, On hire | Reserves stock, including linked accessories. Over-booking shows **red**. |
| Provisional | Doesn't reserve. Shows **amber** if it would cause a shortage when confirmed. |
| Enquiry, Quotation, Returned, Invoiced, Cancelled, Lost | Doesn't affect stock. |

## Backups

- An automatic snapshot is saved each day the app runs (the last 14 are kept) and before every update. They are in `data/backups/`.
- **Settings → Updates → Your data → Download database backup** gives you a single `.db` file to keep somewhere safe. Only admins can download backups and exports, because a backup holds everything, including PINs and connection details.
- To restore one, use **Settings → Updates → Your data → Restore from backup…** and choose the `.db` file.

## Try it with sample data

```bash
python3 server.py --demo --data /tmp/het-demo --port 8766
# then open http://127.0.0.1:8766
```

The sample data includes a K12 speaker with linked accessories.

## Using it from other devices on your network

The computer where Horan Event Tracking is installed acts as the server. Phones, tablets and other computers on the same Wi-Fi or network can open it in their web browser. They all see and edit the same jobs and stock, live. Nothing needs installing on them.

1. On the server computer, go to **Settings → Users → Network access**.
2. Tick **Let other devices on this network connect**, choose a **passcode** of at least 6 characters, and click **Save network access**. The app restarts in a few seconds.
3. The card then lists the address to use, e.g. `http://192.168.1.20:8765/`. Open that on the other device and enter the passcode once. The device stays signed in.

- The server computer never needs the passcode. It needs to be on, awake and running the app for other devices to connect.
- **Signed-in devices** lists every phone and computer that has signed in. **Sign out all other devices**, or changing the passcode, signs them out. Each device can also sign itself out from Settings or the sidebar.
- For safety, these can only be done on the server computer: software updates, restoring a backup, and the network settings themselves. After 5 wrong passcodes, that device has to wait 5 minutes before trying again.
- Only use this on a network you trust, such as your own office or home Wi-Fi. The connection isn't encrypted (http), so don't turn it on for public or venue Wi-Fi.
- **A device can't connect?** Check it's on the same network, not mobile data or a guest network.
  - **Bazzite / Linux:** let the port through the firewall with `sudo firewall-cmd --permanent --add-port=8765/tcp && sudo firewall-cmd --reload`.
  - **Mac:** click **Allow** if asked whether "python3" can accept incoming connections.

## HTTPS (encrypted connections)

By default, other devices connect over plain `http`, which is fine on a network you trust. Turn on HTTPS if other people share the network.

**Turn it on:** as an admin, go to **Settings → Users → Network access → Turn HTTPS on** — on the computer running the app or from any signed-in device. On a server you can also run `horan-rms https on`. The app restarts; a device you turned it on from reloads at the `https://` address. If it can't start, the reason is shown there.

**What changes:**
- Other devices use `https://` at the start of the address. Old `http://` links are sent to the new address automatically.
- The computer running the app carries on exactly as before.
- Passwords and data can no longer be read by anyone else on the network.

**The warning.** The app makes its own certificate, so each device shows a "not secure" warning the first time. You can click through it (the connection is still encrypted), or remove it for good:
1. On the device, open **`http://<address>:8765/trust`** — a page with the certificate and the steps for iPhone, Android, Windows, Mac, Firefox and Chrome. It works before signing in and over plain http, so the browser's warning can't block the download (Chrome sometimes won't download from a page it's warning about).
2. Download the certificate and install it as shown. **Firefox** keeps its own list: use **Install in Firefox** and tick **Trust this CA to identify websites**.
3. Check the fingerprint the device shows matches the one on the page.
4. Open the app with an address the certificate covers (listed on the page and in Settings). The app warns you if the address you're using isn't one of them — for example a Tailscale `….ts.net` name, which it can't cover.

You do this once per device. After that there are no warnings, even if the computer's address changes, because the app renews its own certificate by itself.

**Good to know:**
- The certificate only works for this app on your own network. It can't be used for any website on the internet.
- It needs the `openssl` tool, which Macs and almost all Linux systems (including Bazzite) already have.
- If the computer has a public internet address rather than a private one, that address isn't covered and keeps showing the warning.
- To use your own certificate instead, put `own-cert.pem` and `own-key.pem` in the `tls` folder inside the data folder and restart.
- To turn it off: the same button, or `horan-rms https off`.

## Using it from anywhere (Tailscale)

[Tailscale](https://tailscale.com) is a free app that links your own devices into a private, encrypted network. With it, a phone at a venue or a laptop at home can reach the app without opening anything to the internet.

**Settings → Users → Remote access** walks you through it, on the computer running the app:
1. **Install Tailscale.** The app downloads Tailscale's official installer and runs it. On Linux the computer asks for its password; on a Mac the installer opens for you to follow. If Tailscale is already installed (it comes with Bazzite), this step is ticked.
2. **Turn it on and sign in.** Press **Turn on Tailscale**, enter the computer's password when it asks, then press **Sign in to Tailscale**. Use a Google, Microsoft, Apple or GitHub account, or make a free Tailscale account.
3. **Add your other devices.** Install the Tailscale app on each phone, tablet or laptop and sign in with the same account. Then open the address the card shows, e.g. `http://100.101.102.103:8765/`.

**Good to know:**
- **Network access** must be on, so other devices are allowed to connect.
- Only devices signed in to your Tailscale account can reach the app. People still sign in to the app as usual.
- If HTTPS is on, the app's certificate covers the Tailscale address too.
- The app never sees the computer's password; the computer's own prompt asks for it.
- If no password prompt appears, the card shows the commands to run by hand.
- Turning it on waits for Tailscale's background service to start (restarting it once if needed). If it never starts, the card shows the computer's own reason; `systemctl status tailscaled` on the computer gives more.

**On a server with no screen**, an admin can do steps 1 and 2 from a browser on another device. The card asks for the server's admin password (the one you'd type after `sudo`), because the server can't show a prompt. This only works when:
- the app is in server mode;
- the connection is HTTPS (`horan-rms https on`), so the password is encrypted on its way;
- you're signed in as a named admin user, not just with the shared network passcode.

The password is used once and never saved. After five wrong tries, it waits 15 minutes.

## Running it on a server (no screen)

You can run Horan Event Tracking on a Linux server or mini PC with no screen. Ubuntu, Debian, Fedora and most other systemd distributions work. Everyone then uses it from their own browser over the network. You need Python 3.9 or newer, which these all include (`sudo apt install python3` if it's missing).

1. Copy the zip to the server, extract it, and in that folder run:

   ```bash
   bash install.sh --headless
   ```

   Add `--port 8080` to use a different port.
2. Choose the **passcode** that devices sign in with.
3. Enter your admin password when asked. That's used once to set it to **start at boot** (it runs as you, not as root) and to open the port in **ufw** or **firewalld** if either is running.
4. It prints the address to open on other devices, e.g. `http://192.168.1.50:8765/`.

Manage it over SSH with the `horan-rms` command:

| Command | What it does |
| --- | --- |
| `horan-rms status` | Version, data folder, network on or off, and the addresses to use |
| `horan-rms passcode` | Change the passcode (signs every device out) |
| `horan-rms network on` / `off` | Let other devices connect, or not |
| `horan-rms restart` / `stop` | Restart or stop the server |
| `horan-rms logs` | Show the most recent log lines |
| `horan-rms users` | List the people who can sign in |
| `horan-rms https on` / `off` | Encrypt connections from other devices, using the app's own certificate |
| `horan-rms reset-password username --admin` | Give someone a new password (and make them an admin) |
| `horan-rms headless on\|off` | Server mode: lets admins install updates from any device. The installer turns it on; it's remembered however the server is restarted |

**Updating a server.** From version 1.15, an admin can update it from any signed-in device. Go to **Settings → Updates → Software update → Install update from file…** and choose the new zip. The server backs up its data and the current version, installs the update and restarts, and every device then uses the new version. **Roll back** and **Restore from backup** work the same way. (Without users, anyone signed in with the passcode counts as the admin.)

To get a server running an older version onto 1.15 the first time, update it over SSH: copy the zip to the server, then run `unzip -o horan-event-tracking-1.15.0.zip && cd horan-event-tracking && bash install.sh --headless`. Your data and passcode are kept. After that, use Settings. If Settings still says updates are installed on the server itself, it isn't in server mode: run `horan-rms headless on` on the server once (this also restarts it).

In a container without `sudo` (common with Debian on Proxmox), the installer still installs and starts it but can't make it start at boot. Run the installer as root, or install sudo and add yourself to the sudo group, then run it again.

Network access and the passcode are still changed over SSH, with `horan-rms network on|off` and `horan-rms passcode`. That way nobody can lock everyone out from a browser. Backups are in `~/.local/share/horan-rms/data/backups`; download one any time from **Settings → Updates → Your data**.

## Removing

On a Mac, drag the app from Applications to the Bin. On Linux (or a Terminal install on a Mac), run `bash uninstall.sh` from the unzipped folder. This keeps your data. Add `--purge` to delete the data too.

## Troubleshooting

- **The app won't open (Linux).** Run `horan-rms` in a terminal, or check `journalctl --user -u horan-rms`.
- **The app won't open (Mac).** Check `~/Library/Logs/Horan Event Tracking.log`, or run `bash install.sh` again.
- **Your browser opens the wrong app.** Set a default browser in System Settings, or run `HORAN_RMS_BROWSER=firefox horan-rms`.

---
Horan Event Tracking v1.42.0 · © 2026 Horan AV (James Horan) · MIT licence · written with AI — see [AI_DISCLOSURE.md](AI_DISCLOSURE.md)
