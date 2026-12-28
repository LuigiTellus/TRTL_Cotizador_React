from rest_framework import serializers

from .models import (
    Quotation,
    QuotationPhase,
    QuotationResource,
)

# NB - Inicio: Serializer de fases de cotización
class QuotationPhaseSerializer(serializers.ModelSerializer):

    class Meta:
        model = QuotationPhase

        fields = [
            "id",
            "order",
            "name",
            "percentage",
            "selected_days",
        ]

        read_only_fields = fields
# NB - Fin: Serializer de fases de cotización

# NB - Inicio: Serializer de recursos de cotización
class QuotationResourceSerializer(serializers.ModelSerializer):

    class Meta:
        model = QuotationResource

        fields = [
            "id",
            "tariff",
            "concept_type",
            "concept",
            "resource_number",
            "selected_days",
            "days",
            "hours",
            "hourly_rate_usd",
            "hourly_rate_mxn",
            "total_usd",
            "total_mxn",
        ]

        read_only_fields = fields
# NB - Fin: Serializer de recursos de cotización

# NB - Inicio: Serializer principal de cotizaciones
class QuotationSerializer(serializers.ModelSerializer):

    client_name = serializers.CharField(
        source="client.name",
        read_only=True,
    )

    resources = QuotationResourceSerializer(
        many=True,
        read_only=True,
    )

    phases = QuotationPhaseSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Quotation

        fields = [
            "id",
            "name",
            "client",
            "client_name",
            "start_date",
            "end_date",
            "business_days",
            "exchange_rate",
            "exchange_rate_value",
            "discount_type",
            "discount_value",
            "methodology",
            "comment",
            "estimated_usd",
            "estimated_mxn",
            "discount_usd",
            "discount_mxn",
            "final_usd",
            "final_mxn",
            "status",
            "resources",
            "phases",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields
# NB - Fin: Serializer principal de cotizaciones