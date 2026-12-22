let
    Source = Csv.Document(File.Contents(DataFolder & "/dim_branch.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"branch_id", Int64.Type}, {"branch", type text}, {"region", type text}}, "en-US")
in
    Typed
