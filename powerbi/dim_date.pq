let
    Source = Csv.Document(File.Contents(DataFolder & "/dim_date.csv"), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"date", type date}, {"year", Int64.Type}, {"quarter", Int64.Type}, {"month_number", Int64.Type}, {"month", type text}, {"month_start", type date}}, "en-US")
in
    Typed
