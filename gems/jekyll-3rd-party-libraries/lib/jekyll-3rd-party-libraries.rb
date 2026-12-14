# frozen_string_literal: true

require "jekyll"

module SiteCdnLibraries
  module_function

  def expand_versions(value, version)
    case value
    when Hash
      value.transform_values { |child| expand_versions(child, version) }
    when String
      value.gsub("{{version}}") { version.to_s }
    else
      value
    end
  end

  def configure(libraries)
    return unless libraries

    if libraries["download"]
      raise Jekyll::Errors::FatalException,
            "This site serves third-party libraries from the CDN. Set third_party_libraries.download to false."
    end

    libraries.each_value do |entry|
      next unless entry.is_a?(Hash) && entry["url"].is_a?(Hash)

      entry["url"] = expand_versions(entry["url"], entry["version"])
    end
  end
end

Jekyll::Hooks.register :site, :after_init do |site|
  SiteCdnLibraries.configure(site.config["third_party_libraries"])
end
