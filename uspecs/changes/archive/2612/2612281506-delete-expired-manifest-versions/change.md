---
change_id: 2612281457-delete-expired-manifest-versions
type: fix
scope: [manifests, notes, tests]
issue_url: https://untill.atlassian.net/jira/browse/AIR-5582
---

# Change request: Delete expiring versions from the version manifests

Refs:

- [AIR-5582: air-app-vers: delete old versions from the manifests before 10 January, or every pull request fails](./issue-AIR-5582.md)

## Why

The validation rejects manifest versions older than 365 days, and the first versions reach this limit on 2027-01-10. From then on, no pull request passes validation, so no new POS version can be published through the usual process.

## What

Symptom: from 2027-01-10, 09:00 UTC, the validation fails for every pull request, whatever the pull request changes.

```text
time reaches 2027-01-10, 09:00 UTC
      |
      v
pull request to main starts the validation
      |
      v
manifests/pos--*.yml and the test data   <-- fault: contain fixed release dates from 2026-01-10 on
      |
      v
scripts/validate_manifest.py compares released_at with the current time minus MAX_AGE_DAYS (365)
      |
      v
"released_at is older than 12 months"
      |
      v
unit tests and manifest validation fail
      |
      v
pull request is not merged, no new POS version is published   (symptom)
```

Corrected behavior: the manifests contain only versions that stay within the age limit well after 2027-01-10, every notes file belongs to a listed version, and the result of the validation tests does not depend on the date when they run.

## How

Decisions:

- Keep version 1.19.9 and newer in the live manifest, so that the age limit is next reached on 2027-07-21 and the seven latest versions stay listed
- Leave the entry of the newest live version unchanged, because it is the only entry that the POS evaluates
- Replace all versions of the test manifest with one entry for 1.26.2, the newest live version, so that both manifests share its existing notes file
- Give the new test entry the matchers of the current newest test version, so that the test manifest still covers a default, a country and a location severity
- Write the dates in the test manifests as an age in days and turn them into real dates when a test creates the file, with one helper shared by both test modules, instead of freezing the clock in the validator
- Keep fixed dates in the tests that only parse a timestamp or use a date far outside the limits, because their results do not change with time
- Prove that the tests do not depend on the date by also running them with the clock set after 2027-01-10
- Keep the age rule and its 365-day limit unchanged

Assumptions:

- Released POS versions select and evaluate the newest manifest entry in the same way as the inspected `airc-pos` source
- No one other than developers in the mock mode of the POS uses the test manifest

Out of scope:

- Automatic deletion of old versions, or a warning before the next one reaches the limit
- The startup failure of the validation workflow that occurred on pull request #58

References:

- [age rule of the validator](../../../../../scripts/validate_manifest.py)
- [live manifest](../../../../../manifests/pos--live.yml)
- [test manifest](../../../../../manifests/pos--test.yml)
- [manifest validation tests](../../../../../scripts/test_validate_manifest.py)
- [validation entry point tests](../../../../../scripts/test_validate.py)
- [selection of the newest version in the POS](https://github.com/untillpro/airc-pos/blob/master/lib/classes/services/version_check_service.dart)
- [choice of the live or test manifest in the POS](https://github.com/untillpro/airc-pos/blob/master/lib/classes/constants/version_control.dart)
- [technical design of app versions](https://github.com/untillpro/airs-design/blob/main/uspecs/specs/devops/release/app-vers--td.md)

## Construction

### Tests

- [x] create: [scripts/relative_dates.py](../../../../../scripts/relative_dates.py)
  - Purpose: keep the release dates in test manifests inside the age limit on any day
  - Function that replaces each `N days ago` in a text with the UTC timestamp of that moment, in the format of `released_at`
- [x] update: [scripts/test_validate_manifest.py](../../../../../scripts/test_validate_manifest.py)
  - update: `write_manifest` to resolve relative dates before it writes the file
  - update: replace the `released_at` dates of 2026 with `N days ago`, and keep the order of the dates in each manifest
  - update: write the manifest of `test_utf8_encoded_manifest` with resolved dates too
  - keep: the dates in 2020 and 2099, which test the age limit and the future check
- [x] update: [scripts/test_validate.py](../../../../../scripts/test_validate.py)
  - update: `write_manifest` of `TestValidation` to resolve relative dates before it writes the file
  - update: replace the `released_at` dates of 2026 in the manifests with `N days ago`
  - keep: the fixed dates in `TestValidateISO8601`, which only test parsing

### Manifests and notes

- [x] update: [manifests/pos--live.yml](../../../../../manifests/pos--live.yml)
  - remove: versions 1.1.0, 1.2.0, 1.9.0, 1.12.11, 1.13.4, 1.14.12, 1.15.6, 1.16.5 and 1.17.9
- [x] update: [manifests/pos--test.yml](../../../../../manifests/pos--test.yml)
  - remove: versions 1.0.0, 1.1.0 and 1.2.0
  - add: version 1.26.2 with the `released_at` of the live manifest and the matchers of the removed version 1.2.0
- [x] delete: notes files of the versions that no manifest lists any more
  - [notes/pos--1.0.0.yml](../../../../../notes/pos--1.0.0.yml)
  - [notes/pos--1.1.0.yml](../../../../../notes/pos--1.1.0.yml)
  - [notes/pos--1.2.0.yml](../../../../../notes/pos--1.2.0.yml)
  - [notes/pos--1.9.0.yml](../../../../../notes/pos--1.9.0.yml)
  - [notes/pos--1.12.11.yml](../../../../../notes/pos--1.12.11.yml)
  - [notes/pos--1.13.4.yml](../../../../../notes/pos--1.13.4.yml)
  - [notes/pos--1.14.12.yml](../../../../../notes/pos--1.14.12.yml)
  - [notes/pos--1.15.6.yml](../../../../../notes/pos--1.15.6.yml)
  - [notes/pos--1.16.5.yml](../../../../../notes/pos--1.16.5.yml)
  - [notes/pos--1.17.9.yml](../../../../../notes/pos--1.17.9.yml)
