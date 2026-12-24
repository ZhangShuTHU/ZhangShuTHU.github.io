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
    <button type="button" class="academic-interactive archive-compact" data-archive-compact hidden aria-pressed="true">Expand figures</button>
    <p class="archive-status" role="status" aria-live="polite" aria-atomic="true" data-publications-status hidden></p>
    <details class="archive-source">
      <summary>Citation sources</summary>
      <p>Crossref counts are updated automatically and use a different citation index. The Google Scholar badges show the last saved snapshot. Visit my <a href="https://scholar.google.com/citations?user={{ site.data.socials.scholar_userid }}">Google Scholar profile</a> for the latest Scholar counts.</p>
    </details>
  </div>
</section>

{% capture grouped_publications %}{% bibliography -f papers --group_by type --group_order ascending %}{% endcapture %}
{% assign preferred_sections = 'Journal Articles|Technical Reports|Theses' | split: '|' %}

{% comment %} Jekyll Scholar 7.x emits group headings without IDs. Add IDs only to these existing, recognized groups. {% endcomment %}

<nav class="archive-sections" aria-label="Publication sections" data-publications-sections>
  {% for section in preferred_sections %}
    {% assign section_id = section | slugify %}
    {% capture original_heading %}<h2 class="bibliography">{{ section }}</h2>{% endcapture %}
    {% if grouped_publications contains original_heading %}
      {% capture linked_heading %}<h2 class="bibliography" id="{{ section_id }}" tabindex="-1">{{ section }}</h2>{% endcapture %}
      {% assign grouped_publications = grouped_publications | replace_first: original_heading, linked_heading %}
      <a class="academic-interactive" href="#{{ section_id }}">{{ section }}</a>
    {% endif %}
  {% endfor %}
</nav>

<div class="archive-empty" data-publications-empty hidden>
  <p>No matching publications</p>
  <p>Try a different author, year, or keyword.</p>
  <button type="button" data-publications-clear class="academic-interactive">Clear filter</button>
</div>

<div id="publication-results" class="publications archive-results archive-results--compact">
  {{ grouped_publications }}
</div>
