---
layout: publications
permalink: /publications/
title: 论著/Publications
heading: Publications
heading_zh: 论著
description: Research on energy system modeling, climate policy, and the water–energy–food nexus.
nav: true
nav_order: 1
---

<section class="archive-toolbar" aria-label="Find publications" data-publications-toolbar>
  <div class="archive-filter" hidden>
    <label for="bibsearch">Filter publications <span lang="zh-CN">筛选论著</span></label>
    <div class="archive-filter__row">
      <input type="search" id="bibsearch" placeholder="Title, author, year, or keyword" spellcheck="false" autocomplete="off" aria-controls="publication-results">
      <button type="button" data-publications-clear class="academic-interactive" disabled>Clear</button>
    </div>
  </div>
  <div class="archive-meta">
    <p class="archive-status" role="status" aria-live="polite" aria-atomic="true" data-publications-status hidden></p>
    <details class="archive-source">
      <summary>Citation sources</summary>
      <p>Crossref counts are updated automatically and use a different citation index. The Google Scholar badges show the last saved snapshot. Visit my <a href="https://scholar.google.com/citations?user={{ site.data.socials.scholar_userid }}">Google Scholar profile</a> for the latest Scholar counts.</p>
    </details>
  </div>
</section>

<div class="archive-empty" data-publications-empty hidden>
  <p>No matching publications</p>
  <p>Try a different author, year, or keyword.</p>
  <button type="button" data-publications-clear class="academic-interactive">Clear filter</button>
</div>

<div id="publication-results" class="publications archive-results">
  {% bibliography -f papers --group_by type --group_order ascending %}
</div>
