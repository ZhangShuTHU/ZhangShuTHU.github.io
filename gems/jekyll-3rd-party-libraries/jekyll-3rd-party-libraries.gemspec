# frozen_string_literal: true

Gem::Specification.new do |spec|
  # Keep the name and version expected by al_img_tools. This is a local
  # implementation for this site's CDN-only configuration, not a release.
  spec.name = "jekyll-3rd-party-libraries"
  spec.version = "0.0.1"
  spec.summary = "Resolve pinned CDN URLs for this Jekyll site"
  spec.authors = ["Site maintainers"]
  spec.files = ["lib/jekyll-3rd-party-libraries.rb"]
  spec.require_paths = ["lib"]
  spec.add_dependency "jekyll", ">= 3.6", "< 5.0"
end
