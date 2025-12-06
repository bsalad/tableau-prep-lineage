-- Intermediate model: Ent. AG 989
-- Tableau Prep Node ID: 09ad56ff-77fd-4b6c-b359-26783672fcb4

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
