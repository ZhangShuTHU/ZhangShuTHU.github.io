---
layout: page
permalink: /publications/
title: 论著/Publications
description:
nav: true
nav_order: 1
---

See my [Google Scholar profile](https://scholar.google.com/citations?user=3dCECpgAAAAJ) for the latest Google Scholar counts. Badges labelled **Crossref** are refreshed automatically and use a different citation index. Google Scholar badges on this page show the last saved snapshot.

<!-- _pages/publications.md -->

<!-- Bibsearch Feature -->

{% include bib_search.liquid %}

<div class="publications">
 {% bibliography -f papers --group_by type --group_order ascending %}

</div>
