-- Intermediate model: calc_contract_end_date
-- Tableau Prep Node ID: a9847c3b-82d9-4e69-921f-2b114dba405c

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
