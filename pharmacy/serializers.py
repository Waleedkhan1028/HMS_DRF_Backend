from rest_framework import serializers
from .models import Medicine, PharmacySale
from medical.serializers import PrescriptionSerializer


class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = [ "id","name","manufacturer","price","stock","expiry_date","created_at",]


class PharmacySaleSerializer(serializers.ModelSerializer):
    medicine_info = MedicineSerializer(source="medicine", read_only=True)
    prescription_info = PrescriptionSerializer(source="prescription", read_only=True)

    class Meta:
        model = PharmacySale
        fields = ["id","prescription","medicine","quantity","total_price","sold_at","medicine_info","prescription_info",]

      

    def create(self, validated_data):
       
        medicine = validated_data["medicine"]
        quantity = validated_data["quantity"]

      
        if quantity > medicine.stock:
            raise serializers.ValidationError(
                {"quantity": "Not enough medicine in stock."}
            )

        
        validated_data["total_price"] = medicine.price * quantity

        
        medicine.stock -= quantity
        medicine.save()

        
        sale = PharmacySale.objects.create(**validated_data)

        return sale