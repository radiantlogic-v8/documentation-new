---
title: v7.4.28 Release Notes
description: v7.4.28 Release Notes
---

# RadiantOne v7.4.28 Release Notes

December 18, 2026

These release notes contain important information about security vulnerability fixes and bug fixes for RadiantOne v7.4.
These release notes contain the following sections:

* [Supported Platforms](#supported-platforms)

* [Security Vulnerability Fixes](#security-vulnerability-fixes)

* [Bug Fixes](#bug-fixes)

* [Known Issues/Important Notes](#known-issuesimportant-notes)

* [Patch Installers](#patch-installers)

* [How to Report Problems and Provide Feedback](#how-to-report-problems-and-provide-feedback)

## Supported Platforms

RadiantOne is supported on the following 64-bit platforms:

-   Microsoft Windows Server 2008 R2, 2012 R2, 2016, 2019, 2022
-   Windows Servers Core
-   Red Hat Enterprise Linux v5+
-   Fedora v24+
-   CentOS v7+
-   SUSE Linux Enterprise v11+
-   Ubuntu 16+
-   Oracle Enterprise Linux 7/8/9

For specific hardware requirements of each, read the [system requirements](../system-requirements/v74-system-requirements/) guide. 


## Security-Vulnerability-Fixes

- [IV4-979]: Fix to address the following CVEs:
  - CVE-2023-44483
  - CVE-2026-18036
  - CVE-2026-71891
  - CVE-2026-78254
  - CVE-2026-85532
  - CVE-2026-88920
  - CVE-2026-89238
  - CVE-2026-95616
  - CVE-2026-107314
  - CVE-2026-107315
  - CVE-2026-114939
  - CVE-2026-114940
  - CVE-2026-114943
  - CVE-2026-114944
  - CVE-2026-114946
  - CVE-2026-119078
  - CVE-2026-134841
  - CVE-2026-134842
  - CVE-2026-134843
  - CVE-2026-134844
  - CVE-2026-134845
  - CVE-2026-134846
  - CVE-2026-134847
  - CVE-2026-134848
  - CVE-2026-87795
  - CVE-2026-87824
  - CVE-2026-87825
  - CVE-2026-90560
  - CVE-2026-90852

## Bug Fixes

- [IV4-958, SQ-2213]: Fixed an issue where the SCIM v2 custom data source ignored the "sortby" property, which could leave accounts missing from the persistent cache. Also fixed an issue where the SCIM v2 custom data source stopped reading at the first short page, which could leave entries missing from the persistent cache.
- [IV4-977, SQ-2252]: Fixed an issue where the Global Identity Builder and Identity Data Analysis wizards were hidden in Control Panel for Kubernetes (k8s) licenses.
- [IV4-983, SQ-2246]: Fixed an issue so that the periodic refresh of a persistent cache on a SCIM v2 data source (scimclient2) no longer fails and starts over when an account is deleted in SailPoint while FID is reading the page that contains it. FID now retries only that page, up to 3 times. If the page keeps failing, the refresh fails and the existing cache entries are kept. Also fixed an issue where, on a server that had been running for a long time, a failed periodic refresh was not retried and the cache was not updated until the next scheduled refresh.
- [IV4-984, SQ-2237]: Fixed an issue so that the searches and persistent cache refreshes on views over a SCIM 2.0 (scimclient2) data source, such as SailPoint IdentityIQ, no longer fail with a 400 "invalidFilter" error when the content node has a filter. Since 7.4.21 the node's filter was sent to the SCIM server twice, and the extra copy was not valid SCIM. Existing filters, including ones saved on earlier versions, work again after the upgrade with no configuration change.

## Known Issues/Important Notes

- If the environment variable RLI_CLI_VERBOSE is set to false, it must be temporarily set to true during product installation or update. Failure to do so may result in an incomplete or failed installation. After the installation or update completes successfully, the variable may be reverted to false if desired. If RLI_CLI_VERBOSE is not defined, or is already set to true, no action is required.

For known issues reported after the release, please see the Radiant Logic Knowledge Base: 
https://support.radiantlogic.com/hc/en-us/categories/4412501931540-Known-Issues  

## Patch Installers

To download the patch, click [here](https://files.radiantlogic.com/receive/?packageCode=IX0qTSRyilShjhpxusLWpUDzzb4rduq2tO9F81NhEt4#keycode=Niad1bODfyRmdW8PlGO-5In0mdRKsa0u6551qXXI1rA)
Once logged in, navigate to: `Customer Downloads/update_installers/7.4/<PatchVersion>/`

## How to Report Problems and Provide Feedback

Feedback and problems can be reported from the Support Center/Knowledge Base accessible from: https://support.radiantlogic.com 
If you do not have a user ID and password to access the site, please contact: support@radiantlogic.com.
