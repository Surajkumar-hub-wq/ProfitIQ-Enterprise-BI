let
    Source = Csv.Document(File.Contents(DataFolder & "/fact_inventory.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"date", type date}, {"branch_id", Int64.Type}, {"product_id", Int64.Type}, {"opening_units", Int64.Type}, {"receipts_units", Int64.Type}, {"net_units_sold", Int64.Type}, {"ending_units", Int64.Type}, {"unit_cost", Currency.Type}, {"opening_value", Currency.Type}, {"ending_value", Currency.Type}, {"reorder_point", Int64.Type}}, "en-US")
in
    Typed
