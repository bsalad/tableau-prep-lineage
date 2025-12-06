-- Intermediate model: Join 8
-- Tableau Prep Node ID: 577175d9-e1cb-46dc-8264-5bb541c9d92c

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
