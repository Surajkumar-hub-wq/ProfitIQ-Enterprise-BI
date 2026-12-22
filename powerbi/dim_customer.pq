let
    Source = Csv.Document(File.Contents(DataFolder & "/dim_customer.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"customer_id", Int64.Type}, {"segment", type text}}, "en-US")
in
    Typed
