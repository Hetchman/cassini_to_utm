from django import forms
from .models import TransformationParameters


class CoordinateConversionForm(forms.Form):
    """
    Form for coordinate conversion input.
    """
    CONVERSION_CHOICES = [
        ('cassini_to_utm', 'Cassini to UTM'),
        ('utm_to_cassini', 'UTM to Cassini'),
    ]
    
    conversion_type = forms.ChoiceField(
        choices=CONVERSION_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        initial='cassini_to_utm'
    )
    
    x_coordinate = forms.FloatField(
        label='X Coordinate',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': 'any',
            'placeholder': 'Enter X coordinate'
        }),
        help_text='For Cassini: X coordinate, For UTM: Easting'
    )
    
    y_coordinate = forms.FloatField(
        label='Y Coordinate',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': 'any',
            'placeholder': 'Enter Y coordinate'
        }),
        help_text='For Cassini: Y coordinate, For UTM: Northing'
    )
    
    custom_parameters = forms.BooleanField(
        required=False,
        label='Use custom transformation parameters',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    # Custom parameter fields
    a_parameter = forms.FloatField(
        required=False,
        label='Parameter a',
        initial=0.304963803,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': 'any',
            'placeholder': '0.304963803'
        }),
        help_text='Scale and rotation parameter'
    )
    
    b_parameter = forms.FloatField(
        required=False,
        label='Parameter b',
        initial=0.00023530621,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': 'any',
            'placeholder': '0.00023530621'
        }),
        help_text='Rotation parameter'
    )
    
    tx_parameter = forms.FloatField(
        required=False,
        label='Parameter Tx',
        initial=277440.3028,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': 'any',
            'placeholder': '277440.3028'
        }),
        help_text='Translation parameter X (Easting offset)'
    )
    
    ty_parameter = forms.FloatField(
        required=False,
        label='Parameter Ty',
        initial=10000245.1240,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': 'any',
            'placeholder': '10000245.1240'
        }),
        help_text='Translation parameter Y (Northing offset)'
    )


class BatchConversionForm(forms.Form):
    """
    Form for batch coordinate conversion via CSV upload.
    """
    conversion_type = forms.ChoiceField(
        choices=[
            ('cassini_to_utm', 'Cassini to UTM'),
            ('utm_to_cassini', 'UTM to Cassini'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        initial='cassini_to_utm'
    )
    
    csv_file = forms.FileField(
        label='CSV File',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv'
        }),
        help_text='Upload a CSV file with X,Y coordinates (header row required)'
    )


class TransformationParametersForm(forms.ModelForm):
    """
    Form for managing transformation parameters.
    """
    class Meta:
        model = TransformationParameters
        fields = ['name', 'description', 'a_parameter', 'b_parameter', 
                 'tx_parameter', 'ty_parameter', 'is_default']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'a_parameter': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'b_parameter': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'tx_parameter': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'ty_parameter': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
