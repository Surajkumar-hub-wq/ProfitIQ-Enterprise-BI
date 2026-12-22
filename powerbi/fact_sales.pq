let
    Source = Csv.Document(File.Contents(DataFolder & "/fact_sales.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"sale_id", Int64.Type}, {"date", type date}, {"branch_id", Int64.Type}, {"product_id", Int64.Type}, {"customer_id", Int64.Type}, {"quantity", Int64.Type}, {"returned_units", Int64.Type}, {"gross_sales", Currency.Type}, {"discount_amount", Currency.Type}, {"refund_amount", Currency.Type}, {"net_sales", Currency.Type}, {"cogs", Currency.Type}}, "en-US")
in
    Typed
