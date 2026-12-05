require_relative "../lib/integrationspruefung_oesterreich"
m = IntegrationspruefungOesterreich
raise "total" unless m.naturalisations(jahr: 2025, gebiet: "Österreich mit Ausland") == 25095
raise "wien" unless m.naturalisations(gebiet: "Wien").size == 80
m::TABLES.each { |t| raise t if m.table(t).empty? }
puts "ok"
