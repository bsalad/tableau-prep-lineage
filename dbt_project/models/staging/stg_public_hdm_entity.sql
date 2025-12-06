-- Staging model for hdm_entity (ent)
-- Source: hdm_entity (ent)

{{
    config(
        materialized='view',
        tags=['staging']
    )
}}

select *
from {{ source('tableau_prep_source', 'public_hdm_entity') }}
