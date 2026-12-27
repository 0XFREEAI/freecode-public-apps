# FreeCode public apps

[Open Field Notes](https://myapp.freecode.fun/) in a desktop Chromium browser. The first visit needs internet, storage and enough memory to download and boot the Linux runtime. No group invitation, manual file download or online peer is needed.

## How it works

A first-time visitor opens an approved subdomain. FreeCode Apps fetches the matching directory entry from this repository, downloads the creator’s public package and checks its SHA-256 digest. The browser starts the Next.js app and initializes a local SQLite table with the published records. The app and published table are hosted on GitHub. FreeCode supplies the viewer and runtime.

Visitor edits stay in that browser profile. They do not change the published copy or sync to other visitors. Clearing site data removes local edits. A different release has a separate local disk. A saved private shortcut in the same profile takes priority over a public name. Use a fresh profile to see the public version in that case.

## Publish your own app

1. Open a compatible standalone Next.js archive in [FreeCode Apps](https://beta.freecode.fun/). The shared table uses the browser API at `/api/freecode`. External services and arbitrary database servers are not included.
2. Open **Peer sync**, then create or open the group you want to export. Choose **Export a public app** and **Review shared records**. Select the records you want to publish. Every record is unchecked initially.
3. Review your original archive for secrets and personal information. The export includes the entire original archive and the selected keys and values. Anyone can download and retain it. Never publish a private invite, .fcgroup file, .fcsync snapshot or credentials.
4. Choose **Export selected records + app**. Keep the SHA-256 checksum shown by FreeCode. Upload the `.fcpublic` file to your own public GitHub repository.
5. Submit a pull request to this directory adding `sites/your-name.json`. Use a raw GitHub URL pinned to the full 40-character commit ID. Only a reviewed, merged entry enables the public address. Choosing a private group name alone does not publish anything.

```json
{
  "release": "https://raw.githubusercontent.com/OWNER/REPOSITORY/FULL_COMMIT_ID/release.fcpublic",
  "sha256": "SHA256_OF_THE_BINARY_EXPORT"
}
```

Names use 3–32 lowercase letters, digits or internal hyphens. System names are reserved. A single Base64-encoded file with the suffix `.fcpublic.b64` also works. Compute the checksum over the decoded file. See [the demo entry](sites/myapp.json).

## Review and updates

Review the app code, records, ownership and integrity before merging. The checksum verifies that the bytes match the approved file. It cannot establish that an app is safe. Update an entry with a new commit and checksum for a new release. Removing an entry stops new lookups after caches expire. Existing downloads and Git history may remain accessible.
