# air-app-vers: delete old versions from the manifests before 10 January, or every pull request fails

- URL: https://untill.atlassian.net/jira/browse/AIR-5582
- ID: AIR-5582
- State: in-progress
- Author: Maksim Geraskin
- Labels: none
- Assignees: Denis Gribanov

## Problem

`scripts/validate_manifest.py` of `untillpro/air-app-vers` rejects a manifest that has a version older than 365 days (`MAX_AGE_DAYS`), also when that version was published long ago. The first versions are now almost a year old, so from **2027-01-10, 09:00 UTC** the validation fails for every pull request, and no new POS version can be published.

The next versions to reach the limit:

- `manifests/pos--test.yml`, all three of its versions: 1.0.0 on 2027-01-10, 1.1.0 on 2027-01-15, 1.2.0 on 2027-01-22
- `manifests/pos--live.yml`: 1.1.0 on 2027-01-15, 1.2.0 on 2027-01-22, 1.9.0 on 2027-02-25, 1.12.11 on 2027-04-01

The tests of the validation have fixed dates from 2026-01-10 on, so they start to fail on the same day.

## What to do

- Delete the old versions from both manifests. The more are deleted now, the later this comes back: with only 1.1.0 and 1.2.0 deleted from the live one, it fails again on 2027-02-25
- Add a newer version to `pos--test.yml`, as a manifest with no version is an error too
- Delete the files of `notes/` that no manifest uses any more
- Make the dates in `scripts/test_validate.py` and `scripts/test_validate_manifest.py` relative to today

## Notes

- Deleting old versions does not affect the POS: by its code, `VersionCheckService` of `airc-pos` uses only the newest version of the manifest
- Same repository and script as AIR-5581, so both can go in one pull request. The merge of AIR-5581 makes update notices appear again on every POS, so if that one has to wait, do this one first
- Old versions will have to be deleted regularly, as long as the validation has the limit of 365 days
