// 01_power_query_m.pq  -- paste each query into Home > Get Data > Blank Query > Advanced Editor.
// First create a Text parameter named  DataFolder  e.g.  C:\capstone\data\powerbi\

// ---------- dim_date -------------------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "dim_date.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"date_key", Int64.Type}, {"full_date", type date}, {"year", Int64.Type},
              {"quarter", Int64.Type}, {"month_num", Int64.Type}, {"is_weekend", Int64.Type}}),
    Sorted  = Table.AddColumn(Typed, "month_name_sort", each [month_num], Int64.Type)
in  Sorted

// ---------- dim_customer ---------------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "dim_customer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"age", Int64.Type}, {"signup_date", type date}, {"recency_days", Int64.Type},
              {"frequency", Int64.Type}, {"monetary", type number}, {"customer_profit", type number},
              {"r_score", Int64.Type}, {"f_score", Int64.Type}, {"m_score", Int64.Type}}),
    Seg     = Table.AddColumn(Typed, "segment_order", each
                 if [rfm_segment] = "Champions" then 1 else if [rfm_segment] = "Loyal" then 2 else if [rfm_segment] = "New / Promising" then 3
                 else if [rfm_segment] = "Needs Attention" then 4 else if [rfm_segment] = "At Risk" then 5
                 else if [rfm_segment] = "Hibernating" then 6 else 7, Int64.Type)
in  Seg

// ---------- dim_product ----------------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "dim_product.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"unit_cost", type number}, {"unit_price", type number}, {"unit_margin_pct", Percentage.Type}})
in  Typed

// ---------- dim_campaign ---------------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "dim_campaign.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"start_date", type date}, {"end_date", type date}, {"budget", type number},
              {"spend", type number}, {"impressions", Int64.Type}, {"clicks", Int64.Type}, {"conversions", Int64.Type}})
in  Typed

// ---------- orders ---------------------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "orders.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"date_key", Int64.Type}, {"discount_pct", Percentage.Type}}),
    Band    = Table.AddColumn(Typed, "discount_band", each
                 if [discount_pct] = 0 then "0% (none)" else if [discount_pct] <= 0.10 then "1-10%"
                 else if [discount_pct] <= 0.20 then "11-20%" else "21-25%", type text)
in  Band

// ---------- fact_order_items ----------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "fact_order_items.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"date_key", Int64.Type}, {"quantity", Int64.Type}, {"unit_price", type number},
              {"unit_cost", type number}, {"discount_pct", Percentage.Type}, {"gross_revenue", type number}, {"net_revenue", type number},
              {"cost", type number}, {"profit", type number}, {"is_revenue", Int64.Type}}),
    Slim    = Table.RemoveColumns(Typed, {"unit_cost"})   // cost already materialised in [cost]
in  Slim

// ---------- fact_support_tickets ------------------------------------------
let
    Source  = Csv.Document(File.Contents(DataFolder & "fact_support_tickets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed   = Table.TransformColumnTypes(Headers, {{"date_key", Int64.Type}, {"resolution_hours", type number}, {"csat_score", Int64.Type}}),
    Band    = Table.AddColumn(Typed, "resolution_band", each
                 if [resolution_hours] = null then "Open / n.a." else if [resolution_hours] < 12 then "1) <12h"
                 else if [resolution_hours] < 24 then "2) 12-24h" else if [resolution_hours] < 48 then "3) 24-48h" else "4) 48h+", type text)
in  Band
