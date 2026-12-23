using Microsoft.AnalysisServices.AdomdClient;
using System.Text.Json;
using System.Globalization;

if (args.Length == 1 && args[0] == "--probe") {
    using var probe = new AdomdConnection("Data Source=localhost:1");
    Console.WriteLine(typeof(AdomdConnection).Assembly.FullName);
    return;
}
if (args.Length != 2) throw new ArgumentException("Expected local port and query file");
using var conn = new AdomdConnection($"Data Source=localhost:{args[0]}");
conn.Open();
using var command = conn.CreateCommand();
command.CommandText = File.ReadAllText(args[1]);
command.CommandTimeout = 30;
using var reader = command.ExecuteReader();
var checks = new List<object>();
while (reader.Read()) {
    string check = reader.GetValue(0).ToString() ?? "";
    if (reader.IsDBNull(1) || reader.IsDBNull(2)) throw new Exception($"Blank result for {check}");
    decimal actual = Convert.ToDecimal(reader.GetValue(1), CultureInfo.InvariantCulture);
    decimal expected = Convert.ToDecimal(reader.GetValue(2), CultureInfo.InvariantCulture);
    if (Math.Abs(actual - expected) > 0.01m) throw new Exception($"Mismatch: {check}: actual {actual}, expected {expected}");
    checks.Add(new {check, actual, expected});
}
if (checks.Count != 13) throw new Exception($"Expected 13 reconciliation rows, got {checks.Count}");
Console.WriteLine(JsonSerializer.Serialize(new {status = "PASS", checks}, new JsonSerializerOptions { WriteIndented = true }));
