// Power Query (M) Transformation Script for dim_residents Ingestion
let
    Source = Csv.Document(
        File.Contents("results/exports/dim_residents.csv"),
        [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedColumns = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"resident_id", Int64.Type},
            {"facility_id", Int64.Type},
            {"age", Int64.Type},
            {"gender", type text},
            {"care_level", type text},
            {"primary_payer", type text},
            {"acuity_score", type number},
            {"daily_rate_usd", Currency.Type},
            {"admit_date", type date},
            {"discharge_date", type date},
            {"discharge_reason", type text}
        }
    ),
    FilteredValidAge = Table.SelectRows(TypedColumns, each [age] >= 55 and [age] <= 115),
    AddedStayStatus = Table.AddColumn(
        FilteredValidAge,
        "stay_status",
        each if [discharge_date] = null then "Active Resident" else "Discharged",
        type text
    ),
    AddedLOSDays = Table.AddColumn(
        AddedStayStatus,
        "length_of_stay_days",
        each if [discharge_date] = null
             then Duration.Days(#date(2025, 12, 31) - [admit_date])
             else Duration.Days([discharge_date] - [admit_date]),
        Int64.Type
    )
in
    AddedLOSDays
