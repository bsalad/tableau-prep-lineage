-- Intermediate model: Union 4
-- Tableau Prep Node ID: 24c6f053-8dcc-44ff-9460-cc1d326cb067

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
