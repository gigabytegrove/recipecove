<p align="center">
  <img src="server/web/recipecove-logo.webp" alt="RecipeCove — your family recipes in one place" width="520">
</p>

[Calden integration: scoped, revocable meal planning](docs/CALDEN-MEAL-INTEGRATION.md) is available as an unreleased development candidate. RecipeCove remains the authoritative meal-plan store; existing read-only recipe keys remain unchanged.

# RecipeCove · family recipe manager

<!-- GIGABYTE GROVE REPOSITORY BADGES START -->
<p align="center">
  <a href="https://github.com/gigabytegrove/recipecove"><img alt="GitHub repository" src="https://img.shields.io/badge/GitHub-Repository-181717?logo=github&logoColor=white"></a>
  <a href="https://github.com/gigabytegrove/recipecove/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/gigabytegrove/recipecove?style=flat&label=Stars&logo=github"></a>
  <a href="https://github.com/gigabytegrove/recipecove/issues"><img alt="Issues" src="https://img.shields.io/badge/Issues-View-555555?logo=github"></a>
  <a href="https://github.com/gigabytegrove/recipecove/releases"><img alt="Releases" src="https://img.shields.io/badge/Releases-View-555555?logo=github"></a>
  <a href="https://paypal.me/gigabytegrove"><img alt="Donate via PayPal" src="https://img.shields.io/badge/Donate-PayPal-0070BA?logo=paypal&logoColor=white"></a>
</p>
<p align="center">
  <a href="https://github.com/gigabytegrove/recipecove">Repository</a> · <a href="https://github.com/gigabytegrove/recipecove/stargazers">Stars</a> · <a href="https://github.com/gigabytegrove/recipecove/issues">Issues</a> · <a href="https://github.com/gigabytegrove/recipecove/releases">Releases</a> · <a href="https://paypal.me/gigabytegrove">Donate via PayPal</a>
</p>
<!-- GIGABYTE GROVE REPOSITORY BADGES END -->

**Your recipes. One place.**

RecipeCove is a standalone, self-hosted family recipe manager published by Gigabyte Grove. It uses **one low-resource Docker container** for the server, responsive web application, iPad PWA, and API. There is no KitchenOwl authentication or database dependency. The previously developed recipe importer remains integrated with RecipeCove.

**Web/server: v2.4.2 security update prepared · Docker image refresh required after publication.** Native Android remains on its separately published v2.3.9 build. GitHub: https://github.com/gigabytegrove/recipecove

## Features

- Local username/password accounts, administrator setup code, 30-day sessions and admin account management.
- Four family roles: **administrator** (settings, migration, API keys and account management), **approver** (recipe review, category management and published recipe editing), **contributor** (submit and import recipes), and **viewer** (read-only family collection). Admins can switch on family-wide recipe approval, while individuals can opt to request review of their own submissions. Approvers accept or decline with a reason. Unapproved suggestions are **not** in the main recipe table.
- Recipe categories, including fourteen sensible defaults, full-page recipe views at `/app/recipes/{id}`, photo cards in the library, ingredients, directions, recipe notes, servings, preparation and cooking time, tags, personal "Want to Make" / "Made Before" tracking.
- Recipes may be imported from structured recipe websites, Facebook and Instagram public videos/reels, feed entries, text, screenshots and uploaded video. Where media is available, local FFmpeg/Whisper/Tesseract extracts caption, speech and on-screen text. Some login-restricted social media cannot be downloaded. Without an optional AI parser, conversational transcripts may require editing. Review the preview before saving.
- Native photo upload and **automatic recipe photo capture**. Public image URLs are fetched when a recipe is saved, normalized with Pillow and stored in the persistent `/data/recipe-images` folder. Missing/rejected photos do not prevent saving; users may upload a photo manually. Photos from recipe sites, available social thumbnails and accessible KitchenOwl recipe image URLs are supported. Recipe photos are session-protected.
- Meal planning, recipe-derived shopping lists, check-off and additional manual shopping items, feeds, and an Administration section for migration and app updates.
- An installable PWA for iPad/iOS Safari with touch-friendly screens and directly bookmarkable routes. Android uses a separate native Kotlin/Compose client maintained in a **private** `gigabytegrove/recipecove-android` repository, with its own Gradle wrapper, Android release process and Play package `com.gigabytegrove.recipecove`.
- Built-in platform-agnostic server/PWA updater for checksum-verified compatible GitHub Releases (single container, no Docker socket, deployment integration or additional service).
- Versioned `/api/v2` API with documented OpenAPI contract (`/api/v2/openapi.json`). Administrators can issue revocable, read-only API keys in `/app/admin/api`. API-key holders may read **only** explicitly published recipes and images for future external integrations; family-only recipes, notes, submissions and account data are not exposed.

## Platform-agnostic container deployment

**Fresh installations:** use the Compose example below. **Existing installations:** keep your current Compose project, service key, container name and named volumes; change only the image reference to `ghcr.io/gigabytegrove/recipecove:latest`. Replacing the old stack or renaming its volumes can make existing recipes and users appear missing.

```yaml
services:
  recipecove:
    image: ghcr.io/gigabytegrove/recipecove:latest
    pull_policy: always
    container_name: recipecove
    restart: unless-stopped
    ports:
      - "8999:8999"
    environment:
      WHISPER_MODEL: base
      OMP_NUM_THREADS: "1"
      OMP_THREAD_LIMIT: "1"
      OPENBLAS_NUM_THREADS: "1"
      MKL_NUM_THREADS: "1"
    cpus: 1.0
    mem_limit: 1536m
    memswap_limit: 1536m
    volumes:
      - recipecove-data:/data
      - recipecove-models:/models
      - recipecove-tmp:/tmp
volumes:
  recipecove-data:
  recipecove-models:
  recipecove-tmp:
```

Open `http://YOUR-HOST:8999/app/`, retrieve the first-run setup code from `docker logs recipecove`, and create the administrator account. For remote access, use HTTPS with a reverse proxy. The `/data` volume contains accounts, sessions, recipes, settings, downloaded images and updater state. **Back up the entire `/data` volume** (with a consistent SQLite backup/snapshot); backing up only `forknook.sqlite3` omits photographs. Never discard named volumes during an update.

Existing installations should retain the original Compose service key and named volume names; renaming these would create different volumes and hide existing user data. The repository and image addresses have changed, not the persistent storage identifiers.

After this first image deployment, compatible code/UI updates are available at **Administration → Updates**, `/app/admin/updates`. Versions with new Docker dependencies or launcher requirements must be deployed by pulling an updated image.

### Emergency recovery image update

Run on the Docker host after verifying its Compose service uses `ghcr.io/gigabytegrove/recipecove:latest`. For an existing installation, change only the Compose image reference from `ghcr.io/gigabytegrove/forknook:latest` to `ghcr.io/gigabytegrove/recipecove:latest` first; keep its service key, container name and existing named volumes unchanged:

```bash
curl -fL --retry 3 -o /tmp/recipecove-update.sh \
  https://raw.githubusercontent.com/gigabytegrove/recipecove/main/scripts/update-existing-recipecove.sh
bash -n /tmp/recipecove-update.sh && sudo bash /tmp/recipecove-update.sh
```

The script identifies exactly one running RecipeCove Compose service, validates the Compose project and image, pulls the image, recreates **the existing service** without deleting volumes, waits for the intended release health version, and attempts to restore the prior image on startup failure. Read the script before running it. The original KitchenOwl container/database is never touched.

## Family workflow

1. Create users under `/app/admin/users` and assign **Approver** to the family cook, **Contributor** to recipe senders and **Viewer** to family members who should only browse. Admin accounts retain full access.
2. Switch on **Require approval for family contributors** under `/app/admin/review`. A user may separately enable **Request approval before my recipes enter the family collection** at `/app/review`.
3. Contributors import recipes at `/app/sources` or create one from the library. They review text, choose a photo/category, and submit. The recipe is kept in a separate submissions table until approved; approvers see requests at `/app/review` and admins at `/app/admin/review`.
4. Once approved, the recipe appears in `/app/recipes`, where the family can view the full recipe page, mark it made or want-to-make, plan a meal and create a shopping list from selected recipe ingredients.

## KitchenOwl migration (copy-only)

Open **Administration → Imports & feeds** (`/app/admin/imports`). Provide the KitchenOwl instance's base URL and its authorized long-lived access token, load its households and select one. First choose **Preview migration**, then review the counts and choose **Copy recipes** if you want to proceed. The migration reads the household's recipe list and individual records, preserves compatible ingredient/step fields, copies accessible recipe photos, and keeps external source IDs to prevent re-importing the same KitchenOwl recipe twice. RecipeCove does **not** change or delete anything in KitchenOwl, and the token is not permanently stored in RecipeCove. Some proprietary KitchenOwl metadata or inaccessible image endpoints may require manual review. Repeat the process for each household, then compare the migrated collection against KitchenOwl before decommissioning it. JSON export import remains under **Administration → Backups**.


## Self-contained application updates

Go to **Administration → Updates** (`/app/admin/updates`). RecipeCove checks published GitHub Releases, downloads a checksum-verified server/UI package into the existing `/data/updates` directory, verifies file paths and runtime compatibility, and asks its built-in launcher to restart the application. An unsuccessful start triggers automatic rollback. The `/data` family database and photos are preserved. **No Docker socket, platform API, additional service or second container is involved.**

Application and PWA code are updateable inside the container as long as they remain compatible with the installed runtime. Changes requiring a different base image, operating-system packages, or launcher cannot be performed by an unprivileged container without intervention from the host runtime. RecipeCove reports such a release as incompatible rather than claiming the image itself was updated. For ordinary feature releases, keep runtime dependencies stable to preserve full in-app upgradeability.

The obsolete deployment-platform integration, credentials, UI controls and REST endpoints were removed. On startup, RecipeCove deletes only the obsolete saved integration credential file; accounts, recipes, shopping lists, photos and update history are untouched.

## Developer API / future integrations

Open **Administration → Developer API** to issue or revoke a dedicated `recipes:read` key for a future external integration. An API key is displayed once; keep it on the **integrating server**, never embed it in front-end JavaScript.

```
GET /api/v2/public/recipes?page=1&limit=20&q=soup
GET /api/v2/public/recipes/{recipe_id}
GET /api/v2/public/recipes/{recipe_id}/image
GET /api/v2/openapi.json
X-RecipeCove-API-Key: fnk_<secret>
```

Only recipes that an approver/admin marks `published: true` are returned. The response omits internal notes, evidence, users, meal/shopping lists and review history. WordPress should proxy recipe photo requests server-side with its API key. Public publication is not automatic when approving for family use; the two actions are distinct.

## Native Kotlin Android client (2.3.9 stable)

RecipeCove's Android client is now a separate native **Kotlin + Jetpack Compose** interface. It uses RecipeCove's `/api/v2` endpoints directly; the Java/WebView wrapper and the old Java-only classes are removed. The Google Play application ID is now `com.gigabytegrove.recipecove`, which intentionally differs from previously distributed APKs using `dev.recipebridge.mobile`; existing users must install the new app and sign in again. The approved RecipeCove launcher branding is retained.

Native screens cover sign-in, the recipe/photo library, full-page recipe details, recipe creation/editing, share-sheet link/text/photo/video preview, personal made/want status, shopping list creation from selected recipes, shopping check-off, meal planning, approval decisions, recipe directory search, categories, family settings, and basic account creation. The first screen reuses an existing stored RecipeCove server URL when possible, but users must sign in again with their RecipeCove account because a WebView session is not interchangeable with a native API token. The product release is designated **stable 2.3.9**, matching the server and web application. Device validation, accessibility polish and fuller native administration remain outstanding and must not be represented as verified simply because the version is stable.

Android source, tests, build tools and Play release metadata are located **only** in the private [RecipeCove Android repository](https://github.com/gigabytegrove/recipecove-android) (requires authorized repository access). Build and signing instructions are in that repository's `README.md` and `GOOGLE_PLAY_RELEASE.md`; the public server repository intentionally contains no Android Gradle project or APK build workflow.

[RecipeCove Android privacy policy](docs/ANDROID_PRIVACY.md) is publicly available for Google Play users. The server/web release mechanism remains unchanged and independent of Android builds.

## Tests and limitations

```bash
python -m pip install -r server/requirements.txt pytest
python -m pytest -q server/tests
node --check server/web/forknook.js
```

Integration tests validate roles, permissions, reviews, migration idempotency, image storage/authorization, publishing, default categories, and routing. Browser/device interaction and real-world KitchenOwl/photo/social-media fetching must still be verified against your actual server and family devices before classifying the release as production-ready. When a site refuses photo downloads, RecipeCove preserves the recipe but may leave its picture as a placeholder.

## Discover recipes / searchable recipe directories

Open **Discover recipes** (`/app/discover`) to search the Wikibooks Cookbook or TheMealDB by dish name or ingredient. Browse photo cards, preview a candidate, edit the draft and save using the same family approval rules as all other recipes. Nothing is saved by searching or previewing. Catalogs are queried on demand with no indexing daemon or new container. 

**TheMealDB** supplies structured ingredients and photos. Its public V1 key `1` is for personal/development/testing use; for publicly distributed products, the catalog requires a supporter key, configurable as `FORKNOOK_MEALDB_KEY`. Wikibooks uses its openly available community recipe search and may need manual cleanup because page formatting varies; retain source attribution. These sources require internet connectivity and are optional. RSS/Atom subscriptions remain under **Administration → Imports & feeds**, not in the main recipe discovery browser.

When troubleshooting the KitchenOwl migration, a 422 from `/api/household` generally means KitchenOwl rejected the long-lived token (JWT validation). Generate the token within the same KitchenOwl instance, paste only the token, and use that instance's API-accessible URL. RecipeCove does not retain that token.

The **Administration → Updates** screen distinguishes running server code, embedded image version, and persisted updater state. Application updates require a published checksum-verified release; the built-in updater never controls the host container runtime.

## KitchenOwl long-lived token diagnostics

RecipeCove locally checks JWT formatting and a complete HMAC signature segment before contacting KitchenOwl. This is a formatting check, not verification of authenticity. Known KitchenOwl validation errors, including signature errors and numeric JWT subject compatibility, are shown without echoing the token. Copy the entire LLT from KitchenOwl and revoke any token exposed in chat or logs. Import is read-only and copy-first.

## Expanded discovery

**Discover recipes** defaults to **All recipe sources** and searches multiple public recipe publishers plus TheMealDB and Wikibooks. Publisher searches use documented public WordPress REST search endpoints where offered; individual publisher availability, licensing, and result quality can vary. Search results are previews only, never automatically approved or published. Opening an online publisher result extracts the original site's structured recipe and photograph using the existing importer.

**Optional Food.com community index**: Administration → Imports & feeds accepts a user-supplied `RAW_recipes.csv` or a ZIP containing it from the [Food.com Recipes and User Interactions dataset](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions). Admin must confirm rights to use the dataset. No recipe dataset is bundled or silently downloaded. A streaming import builds `/data/discovery-foodcom.sqlite3` using SQLite FTS5, separate from family data, and can hold approximately 230,000 records. Expect several hundred MB of disk consumption; the dataset is not intended to load entirely in RAM. Search by recipe name or ingredients; click a result to preview and submit through the existing approval process. Imported community records usually do not include a photo; the normal recipe editor permits adding one.

Catalog providers return partial results and identify unavailable external sites rather than presenting a false zero-result claim. No new container, database server, package dependency, platform integration, or subscription is required.

### Live publisher verification

Combined discovery searches use public WordPress REST search APIs from Spend With Pennies, Skinnytaste, The Chunky Chef, Well Plated, The Recipe Critic, Salt & Lavender and Ambitious Kitchen, plus TheMealDB, Wikibooks and any installed offline Food.com collection. Budget Bytes remains selectable individually but is excluded from automatic aggregation because its API sometimes blocks automated clients. Source search results and API availability are not guaranteed, so providers fail independently. Two exact test queries were confirmed externally: Spend With Pennies returned Sticky Bourbon Chicken and Skinnytaste returned Sesame Chicken. Full recipe details are extracted only when a family member explicitly previews a result.

## Version alignment

Web/PWA and server release **v2.3.9 stable** and Android **v2.3.9 stable** use matching product versions. The native Android app uses versionCode **29** in its initial migrated source. The new Play application ID is **`com.gigabytegrove.recipecove`**; previously installed APKs with a different application ID do not upgrade in place and must be reinstalled and signed in again. The Windows build produces a **debug-signed** APK, not a release-signed distributable; stable product versioning does not change that signing distinction. Both platforms continue to have their own automated verification and release artifacts.


### Android branding and safe-area layout (2.3.4)
The native Android sign-in and top bar now display the existing approved RecipeCove PNG logo from the web application (same exact image, unmodified). The green header is replaced by a white header on a warm cream background with terracotta primary actions. Android 15 edge-to-edge rendering uses dark status/navigation icons and Compose `WindowInsets.safeDrawing` once at the application root. The nested Scaffold and NavigationBar do not consume system insets twice. The header therefore appears beneath the phone's clock and notification icons, and content remains within the usable screen bounds. Validate final appearance on actual phones.


### Android Share-to-RecipeCove support (2.3.4)
RecipeCove's native Kotlin Android client registers for Android ACTION_SEND text/HTML, images, and video, plus ACTION_SEND_MULTIPLE media shares and Instagram HTTPS Reel/post ACTION_VIEW links. Android's system Share menu—not a button inside RecipeCove—shows the RecipeCove destination where the originating app allows it. On receipt the client retains the shared URL/text/content URI, asks for native RecipeCove login when necessary, displays an Import shared recipe progress screen, sends the source to RecipeCove's own parsing API, and opens a review/edit screen. Failed extraction retains the incoming share for retry or dismissal. Restricted Instagram posts or inaccessible video sources still cannot be guaranteed extractable; those limitations are reported instead of silently discarding the source. Added Kotlin unit tests for social caption URL extraction to the APK build pipeline. Family approval behavior remains unchanged.


## Release 2.3.4 — everyday cooking improvements

Recipe discovery now offers a read-only preview before importing on web and Android. Android places **Discover** in primary navigation. **Plan to Make** supports choosing a date and, optionally, a meal type. Shopping lists show ingredient names first and preserve the amount separately (for example, **Hot Honey (3 Tbsp)**). Marking an item **Have It** removes it from the active shopping view, while the optional Have It group retains it for undoing the selection.

KitchenOwl re-imports can repair previously missing locally cached photos and restore sectioned Markdown ingredients and instructions when the source provides those fields. Existing edited family recipes are not bulk-overwritten. Migration remains read-only with respect to KitchenOwl. Image restoration is contingent on the source exposing an accessible image URL or authenticated image response; an image cannot be reconstructed when KitchenOwl no longer supplies it.

The web/server update remains self-contained and platform-independent. Native Android builds are separate and use the committed Gradle wrapper; the APK file generated locally is `app/build/outputs/versioned/ (private Android repository) — RecipeCove-v2.3.5-debug.apk`. CI must complete successfully before the release can be considered published or deployment-ready.


## Release 2.3.4 — web session persistence fix

The web client now retains a validated login across browser refreshes using durable same-origin storage. Previously authenticated sessions are migrated on successful verification. Only an authentication rejection invalidates a stored login; transient connection errors or page rendering failures no longer clear it. Logging out still removes the stored token and revokes the server-side session.


## 2.3.4 production UI review

The web sidebar and dashboard use **Plan to Make** terminology, and recipe cards truncate descriptions at a word boundary with an ellipsis. KitchenOwl migration now accepts authenticated same-origin photo URLs with query parameters and does not fetch or cache photographs during migration previews. Previously missing photographs still require a real re-import with valid KitchenOwl credentials and accessible source media. Existing images cannot be fabricated from absent originals.


## Version 2.3.4 — KitchenOwl export repair

The KitchenOwl JSON importer now uses the same source-aware converter as the live API migration. Instead of throwing away ingredients, instructions, notes, time information, and image metadata, it retains compatible fields. Existing imported records can be repaired from an original KitchenOwl JSON export through **Administration → Backups → Repair imported recipes**. Repairs fill missing structured directions and other empty fields; an unchanged original description can be separated into a summary and cooking steps. The operation does not overwrite edited descriptions or existing populated fields. Source photos identified only by bare filenames remain unresolved until the original KitchenOwl media bytes can be retrieved. Migration never invents media URLs or images. Review preview and back up /data before bulk repair.


## 2.3.4 — Review-first recovery from original recipe pages

Approvers and administrators can open any saved recipe with an HTTP(S) source URL and select **Recover from original source**. RecipeCove uses the existing structured website importer, prefers a longer ingredient list or directions list from the source, retains the existing recipe ID and filled fields, and opens the edit form for explicit review. Nothing is saved until the user submits the existing editor. This is intended for incomplete KitchenOwl exports where ingredient quantities exist on the original recipe page but not in the JSON export. It cannot recover an unavailable or inaccessible website, and users must verify accuracy before saving.


## 2.3.4 — About page and CSP compliance

Added an About RecipeCove page in desktop and mobile web navigation, with brand identity, publisher, self-hosting/privacy information and GitHub link. Replaced all three web JavaScript-generated inline `style` attributes with stylesheet classes to comply with `style-src 'self'` without relaxing the content security policy. This removes the browser console errors from the administration and update progress panels.


## 2.3.4 — audit baseline route and CSP regression protection

Adds direct-page support for /app/about and regression tests that ensure unrecognized routes are rejected and the strict style CSP remains in force. A full static source security audit, risk register and remaining priorities are in SECURITY_AUDIT_2026-10-13.md. The audit identifies security work still required; this maintenance release does not claim those risks are solved.


## 2.3.4 — Security hardening

External recipe and image fetches now pin connections to public validated addresses, preserving HTTPS SNI and checking redirects. Android HTTP logins require explicit per-origin risk acceptance; Android session tokens migrate to Keystore AES-GCM encrypted storage. Web HTTP sessions also require explicit per-origin risk acceptance. Server CI tokens now use least privilege and immutable action revisions. A weekly dependency security scanning workflow has been added. Security work still outstanding includes browser HttpOnly cookie migration, fully deterministic runtime images, and on-deployment penetration testing.


## RecipeCove rename rollout (2.3.4, historical migration guidance)

**Historical note:** The migration to `gigabytegrove/recipecove` was completed in v2.3.8. New installations and current updates use the RecipeCove repository. Older release bundles retained legacy asset names to support upgrades from existing deployments. The REST API path `/api/v2`, database schema, saved recipe photographs, user identities, Android package identifier and Android session storage names remain unchanged for upgrade compatibility. They are internal compatibility identifiers, not user-facing branding. The existing Compose data volume and service key stay unchanged deliberately to prevent losing persisted data. After installation and repo rename, future releases use the new URL and product name.

The approved new artwork is derived from the supplied RecipeCove logo; web assets are `recipecove-logo.svg` and `recipecove-icon.svg`. The native Android app uses a VectorDrawable emblem.


## 2.3.4 — Final RecipeCove migration package

This patch release includes the exact owner-approved RecipeCove branding assets, native Android artwork, transitional updater compatibility and completed release verification. The source repository is now gigabytegrove/recipecove. The data volume, Android application identifier, and legacy updater package names remain compatible with previous installations. The repository rename is complete.


## 2.3.4 — Rebrand asset corrections

Fix the RecipeCove logo asset reference and allow the approved WebP icon through the application asset server. This historical release corrected branding assets before the repository rename. It preserves all previous installation compatibility identifiers and data.


## 2.3.4 — Android branding and password entry

Android uses the **exact approved RecipeCove wordmark and cookbook icon**, matching the web app. The login password field provides Show/Hide, requests the Android password keyboard with autocorrect disabled, and keeps entered characters unchanged rather than trimming the password. The visible logo uses Fit instead of Crop. Native app package and saved sessions remain compatible.


## 2.3.4 — Android polish and Discover preview repair

The Android header now uses the approved transparent RecipeCove vector wordmark on a matching cream background, without the unnecessary Refresh button. More shows the installed app version automatically rather than a hard-coded old version or implementation details. Discover now opens results using each recipe's actual provider, resolving HTTP 422 errors when browsing results from All recipe sources. The existing package ID, storage and server API remain compatible.

## 2.3.5 — Full Android recipe views and clearer updates

**Android:** Discover results open a full, scrollable recipe page instead of an oversized dialog. The page shows the recipe photo (when the source provides one), name, servings and preparation time, ingredients, directions, and an explicit **Import and review recipe** action. Returning to Discover preserves search results, selected directory, and search text. The app uses authenticated RecipeCove requests for private images and a redirect-aware image loader for external public image CDNs, with a clear placeholder when a source does not supply a photo.

**Server:** While previewing a directory recipe, RecipeCove makes a bounded, SSRF-protected best-effort copy of supported public images into the existing private image store, avoiding many third-party hotlinking failures. Recipe previews do not save or publish a recipe; normal contributor roles, approvals, and saving rules are preserved.

**Web updater:** Administration → Updates checks for releases automatically, prominently shows the installed and newest versions, explains whether you are current or have an update available, shows release highlights, and uses a live five-stage progress view for download, verification, installation, restart, and completion. The progress display disappears when the operation finishes. Updates still run inside the existing RecipeCove container, without any Docker socket or third-party updater service. Releases that require new system dependencies or a Docker image are called out rather than pretending to install successfully.

**Migration compatibility:** The existing database, API, local media, session state, persistent volumes, Android package ID, GitHub rename bridge, verified update bundles, and rollback behavior are unchanged.


## 2.3.6 — Android Discover navigation and Recipe Critic resilience

**Android:** Discover remembers the exact scroll location after viewing a recipe and returning to results. Search submissions intentionally reset the list to the beginning. Recipe cards show loading feedback while authenticated photographs download, instead of falsely saying no photo exists; successfully loaded preview photographs become available to the corresponding result card. The logo has a transparent safety margin and a responsive header footprint, so the full RecipeCove wordmark remains visible without cropping or a white background.

**Publisher recipes:** WordPress-based discovery sources, including The Recipe Critic, attempt one batched featured-media metadata request for search-result thumbnails. Publisher preview failures now try the public WordPress post content when available. When an article is inaccessible or lacks usable ingredient/direction markup, RecipeCove preserves its original URL and offers an explicitly incomplete draft for manual review instead of misleading users with an unhelpful HTTP 422. Invalid or non-whitelisted URLs still return HTTP 422. Manual approval and recipe saving remain unchanged.

**Compatibility:** This release preserves the 2.3.5 design baseline, existing database and photos, self-hosted updater, Android package identifier, API contract, and deployment environment. No external update service is introduced.


## 2.3.7 — Organize recipes with shared folders and categories

RecipeCove now has **shared recipe folders** alongside existing categories. A folder is a named group such as “Family Favorites” or “Holiday Baking”; each recipe may belong to zero, one, or several folders without copying the recipe. Categories still describe the recipe type (for example Dinner or Dessert). All existing recipes remain visible in All Recipes and do not need to be migrated manually.

**Web:** Use Home → Browse your recipes for immediate folder/category shortcuts; Recipes has Folder, Category, Status, and Search filters. Use **Manage folders & categories** to create, rename, delete or browse a folder. The recipe editor supports multiple folder checkboxes, and recipe details show their folder badges.

**Android:** The main Recipes screen has horizontal folder/category filter chips. Approvers can create, rename and delete folders and create new categories without going to the web app. When creating or editing a recipe, select one category and any number of folders. Folder and category assignments are visible on the recipe screen.

**Permissions and safety:** Folder browsing works for every signed-in family member. Folder/category creation and folder management follow the existing approver permission. Changing an approved recipe still follows existing contribution/approval rules. Folder deletion removes folder assignments only; recipe content, photos, and other folders remain. Pending recipe submissions preserve folder selections and validate their existence before approval. The existing database and Docker volume are reused, with an additive SQLite table for folder names; no recipe data is reset.

## v2.4.1 — Security dependency update (Docker image required)

**Security action required for installations running v2.4.0 or earlier:** Redeploy the updated `ghcr.io/gigabytegrove/recipecove:2.4.1` image using your current Compose project, Dokploy application, or existing container manager. Preserve **the exact same `/data` volume**, service identifier, configuration and environment variables. Take a consistent backup before replacing an image. Do not remove the persistent volume.

This is intentionally **not** an in-app-only update. Python packages are installed in the immutable Docker image, so updating application code via Administration → Updates cannot remove vulnerable dependencies. The screen displays the version, security notes and a container-update notice rather than offering a misleading Install button.

The refreshed image updates vulnerable **python-multipart, Pillow, Starlette and cryptography**, plus FastAPI, Uvicorn and Pydantic for compatibility. Both server tests and dependency advisories must pass before a security-patched image may be published. Tablet Mode, recipe data, accounts and normal web/PWA behavior are unchanged.

## v2.4 — Tablet Mode for cooking

RecipeCove v2.4 adds **Tablet Mode** to the self-hosted web/PWA experience. Open a recipe and choose **Start Tablet Mode**, or choose **Cook** from the recipes list. This dedicated cooking interface offers ingredient and step checklists, conservative substitution guidance and personal replacements, on-device progress recovery, and responsive portrait/landscape layouts. The built-in keep-awake option uses browser Screen Wake Lock where available; iPad Air 2 users can use Guided Access or the Auto-Lock setting instead.

See [Tablet Mode setup and iPad Air 2 instructions](docs/TABLET-MODE.md). The native Android app is separately maintained and has not been silently replaced or represented as a native v2.4 implementation.

## v2.3.9 — Repository and public identity

RecipeCove now links exclusively to [gigabytegrove/recipecove](https://github.com/gigabytegrove/recipecove) for current source and releases. The About screen, public-facing API descriptions, setup messages, feed requests, Docker image metadata and service worker cache use the RecipeCove name. Database filenames, Docker Compose service/volume identifiers in existing deployments, existing API key prefixes and Android application IDs remain unchanged on purpose. Stable releases start at v2.3.0 in the public release history; older application data remains migration-compatible.

## Support Gigabyte Grove

If this project is useful to you, you can support ongoing Gigabyte Grove development with an optional [PayPal donation](https://paypal.me/gigabytegrove). Donations are appreciated but never required to use this repository.
