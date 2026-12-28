---
layout: academic-utility
title: News
utility_heading: News
utility_heading_zh: 动态
utility_kind: news
utility_style: true
description: Research announcements, funding, and academic milestones.
permalink: /news/
---

{% assign announcements = site.news | sort: 'date' | reverse %}
{% assign announcement_years = announcements | group_by_exp: 'item', "item.date | date: '%Y'" %}

<div class="utility-news-timeline">
  {% for year in announcement_years %}
    <section class="utility-news-year" aria-labelledby="news-year-{{ year.name }}">
      <h2 id="news-year-{{ year.name }}">{{ year.name }}</h2>
      <ol class="utility-news-list" role="list">
        {% for item in year.items %}
          <li class="utility-news-entry">
            <time datetime="{{ item.date | date: '%Y-%m-%d' }}">{{ item.date | date: '%b %-d' }}</time>
            <div class="utility-news-entry-copy">
              {% if item.news_category %}<p class="utility-caption">{{ item.news_category | escape }}</p>{% endif %}
              <h3>{{ item.utility_heading | default: item.title | escape }}</h3>
              {% if item.news_summary %}<p class="utility-news-excerpt">{{ item.news_summary | escape }}</p>{% endif %}
              <a class="utility-read-more academic-interactive" href="{{ item.url | relative_url }}" aria-label="Read update: {{ item.utility_heading | default: item.title | escape }}">
                <span class="link-label">Read update</span> <span class="link-arrow" aria-hidden="true">→</span>
              </a>
            </div>
          </li>
        {% endfor %}
      </ol>
    </section>
  {% endfor %}
</div>
