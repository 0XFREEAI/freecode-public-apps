# FreeCode public apps

[Open Field Notes](https://myapp.freecode.fun/) in a desktop Chromium browser. The first visit needs internet, storage and enough memory to download and boot the Linux runtime. No group invitation, manual file download or online peer is needed.

## How it works

The browser verifies the approved package against its SHA-256 digest and runs Next.js and SQLite locally. GitHub hosts the app release. Public boards with sharing enabled read the latest confirmed records from the [public data repository](https://github.com/0XFREEAI/freecode-public-data). This works when all previous visitors are offline.

**Public edits are visible to everyone.** Anyone can edit or delete records on the shared board. Earlier values can remain in Git history. Never enter passwords, personal details or sensitive information. Before the first edit in a session, the browser asks whether you want to publish changes. Wait for the GitHub version to advance before closing the browser.

The FreeCode relay handles requests in memory and notifies other browsers after GitHub confirms writes. It needs internet access. If a record changes while you are editing it, refresh your view and retry. A failed or unconfirmed save is not a durable edit.

Choose **My local copy** on a shared board to open the previous device-only version. Edits made there stay on that device. Earlier private records are never automatically published. Unshared releases continue to use a local copy of the published data. Saved private shortcuts take priority over public names in the same profile.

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

## Enabling a shared board

An owner must approve public editing. Create a matching table in the data repository using its documented format, then set `"shared": true` on the approved directory entry. The release digest must match exactly. Publish only records that everyone should see. Do not upload a local database. Use the browser's `/api/freecode` records API and refresh on the `freecode:change` window event.

For a release upgrade, review the existing table, update the data release digest and directory together, and advance the table version. Keep deletion markers to prevent old records from returning.
