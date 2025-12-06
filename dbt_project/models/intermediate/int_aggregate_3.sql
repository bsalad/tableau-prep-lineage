-- Intermediate model: Aggregate 3
-- Tableau Prep Node ID: 2b630502-c7bc-40e5-899e-553bbf8c61c7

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
