# frozen_string_literal: true
require "csv"

# Austrian naturalisation statistics (Statistik Austria, 1946-2026), ÖIF integration exam A2/B1 pass rates and Staatsbürgerschaftstest rules as CSV.
module IntegrationspruefungOesterreich
  VERSION = "1.0.0"
  HOMEPAGE = "https://integrationspruefung.at/"
  TABLES = ["einbuergerungen_1946_2025_bundesland", "einbuergerungen_2025_rechtsgrund_bundesland", "einbuergerungen_2025_staatsangehoerigkeit_bundesland", "einbuergerungen_58c_staatsangehoerigkeit_2021_2025", "einbuergerungen_alter_geschlecht_2014_2025", "einbuergerungen_inland_merkmale_2014_2025", "einbuergerungen_quartal_2002_2026_bundesland", "einbuergerungen_rechtsgrund_2014_2025", "einbuergerungen_staatsangehoerigkeit_2014_2025", "einbuergerungsrate_1991_2025_bundesland", "oeif_integrationspruefung_antritte_2017_2023q1_bundesland", "oeif_integrationspruefung_erfolgsquote_2023_2025", "quellen", "regeln_staatsbuergerschaftstest_integrationspruefung"].freeze
  MAIN_TABLE = "einbuergerungen_1946_2025_bundesland"
  DATA_DIR = File.expand_path("../data", __dir__)

  def self.raw_csv(name)
    name = name.delete_suffix(".csv")
    raise KeyError, "unknown table: #{name}" unless TABLES.include?(name)
    File.read(File.join(DATA_DIR, "#{name}.csv"), encoding: "UTF-8")
  end

  def self.table(name)
    @cache ||= {}
    key = name.delete_suffix(".csv")
    @cache[key] ||= CSV.parse(raw_csv(key), headers: true).map(&:to_h).freeze
    @cache[key].map(&:dup)
  end

  def self.naturalisations(jahr: nil, gebiet: nil)
    rows = table(MAIN_TABLE).select do |r|
      (jahr.nil? || r["jahr"] == jahr.to_s) && (gebiet.nil? || r["gebiet"] == gebiet)
    end
    return rows if jahr.nil? || gebiet.nil?
    v = rows.first && rows.first["einbuergerungen"]
    v.nil? || v.empty? ? nil : v.to_i
  end
end
