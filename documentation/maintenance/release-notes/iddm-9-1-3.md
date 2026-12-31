---
title: RadiantOne IDDM v9.1.3 Release Notes
description: RadiantOne IDDM v9.1.3 Release Notes
---

# RadiantOne Identity Data Management v9.1.3 Release Notes

December 31, 2026

These release notes contain important information about security fixes and bug fixes for RadiantOne Identity Data Management v9.1.3

These release notes contain the following sections:

[Security Vulnerability Fixes](#security-vulnerability-fixes)

[Bug Fixes](#bug-fixes)

[Known Issues](#known-issues)

[How to Report Problems and Provide Feedback](#how-to-report-problems-and-provide-feedback)

## Security Vulnerability Fixes

- [V9-1336]: Fix to address: CVE-2025-22228, CVE-2026-2332, CVE-2026-22732, CVE-2026-41707, CVE-2026-47884, CVE-2026-59270, CVE-2026-59273, CVE-2026-59411, CVE-2026-59414, CVE-2026-59469, CVE-2026-59494, CVE-2026-59497, CVE-2026-95517, CVE-2026-123882, CVE-2026-135460, CVE-2026-135461, CVE-2026-135902, CVE-2026-147407, CVE-2024-38816, CVE-2024-38819, CVE-2025-41242, CVE-2025-41249, CVE-2026-19203, CVE-2026-22737, CVE-2026-22740, CVE-2026-41720, CVE-2026-41841, CVE-2026-41842, CVE-2026-41843, CVE-2026-41849, CVE-2026-41850, CVE-2026-41851, CVE-2026-47838, CVE-2026-47842, CVE-2026-47879, CVE-2026-47885, CVE-2026-47886, CVE-2026-47889, CVE-2026-59276, CVE-2026-59280, CVE-2026-59281, CVE-2026-59282, CVE-2026-59283, CVE-2026-59284, CVE-2026-59316, CVE-2026-59322, CVE-2026-59324, CVE-2026-59368, CVE-2026-59374, CVE-2026-59400, CVE-2026-59409, CVE-2026-59418, CVE-2026-59419, CVE-2026-59420, CVE-2026-59422, CVE-2026-59424, CVE-2026-59425, CVE-2026-59426, CVE-2026-59427, CVE-2026-59443, CVE-2026-59449, CVE-2026-59451, CVE-2026-59468, CVE-2026-59481, CVE-2026-59484, CVE-2026-59485, CVE-2026-59486, CVE-2026-59487, CVE-2026-59495, CVE-2026-59496, CVE-2026-116600, CVE-2026-116830, CVE-2026-118233, CVE-2026-118436, CVE-2026-118580, CVE-2026-121649, CVE-2026-123896, CVE-2026-123897, CVE-2026-132614, CVE-2026-133868, CVE-2026-135103, CVE-2026-136450, CVE-2026-137115, CVE-2026-137599, CVE-2026-137918, CVE-2026-138046, CVE-2026-142183, CVE-2026-142546, CVE-2026-147409, CVE-2026-147416, and CVE-2026-147424.

>[!note] Detailed vulnerability reports for the vulnerabilities addressed in this release are available here: [Security Vulnerability Report](../vulnerability-report).

## Bug Fixes

- [V9-1325, SQ-2247]: Fixed an issue with inter-cluster replication when the replicationjournal data source uses a Directory Replicators service account instead of Directory Manager. Remote clusters now register in the replication topology, and the Replication Monitoring tab shows their status.
- [V9-1326, SQ-2091]: Fixed an issue where paged search did not work properly when an ACI requires certificate-level authentication.
- [V9-1340]: Fixed an issue with certificate-based login to the classic Control Panel. Since 8.3.0 the Control Panel did not ask the browser for a client certificate, even with certificate login enabled, so users always got the username and password form. The Control Panel now requests a client certificate and logs in the user it maps to. The Access Control menu item and the Client Certificate Truststore page in the classic Control Panel settings also show again.

## Known Issues

There are no known issues identified in this release.

For known issues reported after the release, please see the Radiant Logic Knowledge Base:

https://support.radiantlogic.com/hc/en-us/categories/4412501931540-Known-Issues

## How to Report Problems and Provide Feedback

Feedback and problems can be reported from the Support Center/Knowledge Base accessible from: https://support.radiantlogic.com

If you do not have a user ID and password to access the site, please contact: support@radiantlogic.com
