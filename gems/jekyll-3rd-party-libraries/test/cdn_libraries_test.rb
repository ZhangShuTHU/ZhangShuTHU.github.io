# frozen_string_literal: true

require "minitest/autorun"
require "jekyll-3rd-party-libraries"

class CdnLibrariesTest < Minitest::Test
  def test_expands_nested_urls_without_changing_integrity_or_fixed_urls
    libraries = {
      "download" => false,
      "demo" => {
        "version" => "1.2.3",
        "url" => {
          "css" => "https://cdn.example/demo@{{version}}/style.css",
          "js" => {
            "modern" => "https://cdn.example/demo@{{version}}/modern.js",
            "legacy" => "https://cdn.example/demo@1.0.0/legacy.js"
          }
        },
        "integrity" => { "css" => "sha256-unchanged" }
      }
    }

    2.times { SiteCdnLibraries.configure(libraries) }

    demo = libraries.fetch("demo")
    assert_equal "https://cdn.example/demo@1.2.3/style.css", demo.dig("url", "css")
    assert_equal "https://cdn.example/demo@1.2.3/modern.js", demo.dig("url", "js", "modern")
    assert_equal "https://cdn.example/demo@1.0.0/legacy.js", demo.dig("url", "js", "legacy")
    assert_equal "sha256-unchanged", demo.dig("integrity", "css")
  end

  def test_rejects_local_asset_downloading
    assert_raises(Jekyll::Errors::FatalException) do
      SiteCdnLibraries.configure("download" => true)
    end
  end
end
