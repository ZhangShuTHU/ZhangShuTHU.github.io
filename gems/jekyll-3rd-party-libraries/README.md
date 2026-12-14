# Site-local CDN URL resolver

`al_img_tools` depends on `jekyll-3rd-party-libraries` 0.0.1, whose
released version requires `css_parser < 2`. This path gem implements the
one behavior used by this site: replacing the `{{version}}` token in the
configured CDN URLs, including nested URLs. It never fetches assets or
parses stylesheets. URLs without placeholders and integrity metadata are
unchanged.

Keep `third_party_libraries.download: false`. Local downloading is not
supported by this replacement. Remove the path gem when the image plugin
no longer needs it or a compatible upstream version can safely replace it.
