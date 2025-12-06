-- Intermediate model: PARA years
-- Tableau Prep Node ID: d652ead3-97d2-4527-a48e-aa52966c7bb9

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
