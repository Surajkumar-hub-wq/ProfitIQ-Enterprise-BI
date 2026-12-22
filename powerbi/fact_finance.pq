let
    Source = Csv.Document(File.Contents(DataFolder & "/fact_finance.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"date", type date}, {"branch_id", Int64.Type}, {"revenue_budget", Currency.Type}, {"profit_budget", Currency.Type}, {"opex", Currency.Type}}, "en-US")
in
    Typed
