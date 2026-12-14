source 'https://rubygems.org'

gem 'jekyll'

# Core plugins that directly affect site building
group :jekyll_plugins do
    # CDN-only resolver; avoids the legacy downloader and its CSS parser.
    gem 'jekyll-3rd-party-libraries', path: 'gems/jekyll-3rd-party-libraries'
    gem 'jekyll-archives-v2'
    gem 'jekyll-cache-bust'
    gem 'jekyll-email-protect'
    gem 'jekyll-feed'
    gem 'jekyll-get-json'
    gem 'jekyll-imagemagick'
    gem 'jekyll-jupyter-notebook'
    gem 'jekyll-link-attributes'
    gem 'jekyll-minifier'
    gem 'jekyll-paginate-v2'
    gem 'jekyll-regex-replace'
    gem 'jekyll-scholar'
    gem 'jekyll-sitemap'
    gem 'jekyll-socials'
    gem 'jekyll-tabs'
    gem 'jekyll-terser', :git => "https://github.com/RobertoJBeltran/jekyll-terser.git"
    gem 'jekyll-toc'
    gem 'jekyll-twitter-plugin'
    gem 'jemoji'

    gem 'classifier-reborn'  # used for content categorization during the build
end

# Gems for development or external data fetching (outside :jekyll_plugins)
group :other_plugins do
    # Patched 8.0 release for GHSA-8474-xrp6-wh69.
    gem 'activesupport', '~> 8.0.0', '>= 8.0.5.2'
    gem 'observer'       # used by jekyll-scholar
    gem 'ostruct'        # used by jekyll-twitter-plugin
    # gem 'terser'         # used by jekyll-terser
    # gem 'unicode_utils' -- should be already installed by jekyll
    # gem 'webrick' -- should be already installed by jekyll
end

# Gems for al-folio plugins
group :al_folio_plugins do
    gem 'al_folio_core', '= 1.0.15'
    gem 'al_icons', '= 1.0.0'
    gem 'al_folio_cv', '= 1.0.2'
    gem 'al_folio_distill', '= 1.0.3'
    gem 'al_folio_upgrade', '= 1.0.3'
    gem 'al_folio_bootstrap_compat', '= 1.0.0'
    gem 'al_cookie', '= 1.0.1'

    gem 'al_analytics', '= 1.0.2'
    # Upstream commit allows Active Support 8; the published 1.0.1 caps it below 8.
    gem 'al_citations', '= 1.0.1', git: 'https://github.com/al-org-dev/al-citations.git',
        ref: 'ef8ab02fbd4f1383d5126616be02afd985f3b355'
    gem 'al_ext_posts', '= 1.0.3'
    gem 'al_img_tools', '= 1.0.3'
    gem 'al_search', '= 1.0.3'
    gem 'al_charts', '= 1.0.1'
    gem 'al_math', '= 1.0.2'
    gem 'al_comments', '= 1.0.0'
    gem 'al_newsletter', '= 1.0.0'

    gem 'al_email_protect', '= 1.0.1'
    gem 'al_marimo', '= 1.0.0'
    gem 'al_rtl', '= 1.0.0'
end
