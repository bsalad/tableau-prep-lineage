-- Intermediate model: END
-- Tableau Prep Node ID: a3b58da9-cef0-4651-ab0e-5cabd6e0a9b9

{{
    config(
        materialized='view',
        tags=['intermediate']
    )
}}

with source_data as (
    -- TODO: Reference upstream model
    select * from {{ ref('upstream_model') }}
)

select * from source_data
