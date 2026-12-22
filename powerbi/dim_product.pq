let
    Source = Csv.Document(File.Contents(DataFolder & "/dim_product.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"product_id", Int64.Type}, {"product", type text}, {"category", type text}, {"list_price", Currency.Type}, {"unit_cost", Currency.Type}}, "en-US")
in
    Typed
