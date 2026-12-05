Gem::Specification.new do |s|
  s.name        = "integrationspruefung_oesterreich"
  s.version     = "1.0.0"
  s.summary     = "Austrian naturalisation statistics (Statistik Austria, 1946-2026), ÖIF integration exam A2/B1 pass rates and Staatsbürgerschaftstest rules as CSV."
  s.description = "Statistik Austria naturalisation tables 1946-2026, OeIF integration exam A2/B1 attempts and pass rates, and the rules of the Austrian Staatsbuergerschaftstest, bundled as CSV. From integrationspruefung.at."
  s.authors     = ["Nesra Vomigarbi"]
  s.homepage    = "https://integrationspruefung.at/"
  s.license     = "CC-BY-4.0"
  s.files       = Dir["lib/**/*.rb", "data/*.csv", "README.md", "LICENSE", "CITATION.cff"]
  s.required_ruby_version = ">= 2.7"
  s.metadata    = {
    "homepage_uri" => "https://integrationspruefung.at/",
    "source_code_uri" => "https://github.com/nesravomigarbi/integrationspruefung-oesterreich-2026",
    "documentation_uri" => "https://github.com/nesravomigarbi/integrationspruefung-oesterreich-2026#readme",
    "bug_tracker_uri" => "https://github.com/nesravomigarbi/integrationspruefung-oesterreich-2026/issues"
  }
end
