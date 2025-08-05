import csv
import json
from io import StringIO
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View

from .forms import CoordinateConversionForm, BatchConversionForm
from .models import ConversionHistory
from conversion import CassiniUTMConverter


class IndexView(View):
    """
    Main view for coordinate conversion.
    """
    def get(self, request):
        form = CoordinateConversionForm()
        recent_conversions = ConversionHistory.objects.all()[:10]
        return render(request, 'converter/index.html', {
            'form': form,
            'recent_conversions': recent_conversions
        })
    
    def post(self, request):
        form = CoordinateConversionForm(request.POST)
        recent_conversions = ConversionHistory.objects.all()[:10]
        
        if form.is_valid():
            try:
                # Get form data
                conversion_type = form.cleaned_data['conversion_type']
                x = form.cleaned_data['x_coordinate']
                y = form.cleaned_data['y_coordinate']
                
                # Initialize converter
                converter = CassiniUTMConverter()
                
                # Set custom parameters if specified
                if form.cleaned_data.get('custom_parameters'):
                    a = form.cleaned_data['a_parameter']
                    b = form.cleaned_data['b_parameter']
                    tx = form.cleaned_data['tx_parameter']
                    ty = form.cleaned_data['ty_parameter']
                    converter.set_parameters(a, b, tx, ty)
                
                # Perform conversion
                if conversion_type == 'cassini_to_utm':
                    result_x, result_y = converter.cassini_to_utm(x, y)
                    result_label_x = 'UTM Easting'
                    result_label_y = 'UTM Northing'
                else:
                    result_x, result_y = converter.utm_to_cassini(x, y)
                    result_label_x = 'Cassini X'
                    result_label_y = 'Cassini Y'
                
                # Save to history
                ConversionHistory.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    conversion_type=conversion_type,
                    input_x=x,
                    input_y=y,
                    output_x=result_x,
                    output_y=result_y
                )
                
                # Prepare result context
                result = {
                    'success': True,
                    'input_x': x,
                    'input_y': y,
                    'output_x': result_x,
                    'output_y': result_y,
                    'conversion_type': conversion_type,
                    'result_label_x': result_label_x,
                    'result_label_y': result_label_y,
                }
                
                messages.success(request, 'Conversion completed successfully!')
                
            except Exception as e:
                messages.error(request, f'Conversion failed: {str(e)}')
                result = None
        else:
            result = None
            messages.error(request, 'Please check your input values.')
        
        return render(request, 'converter/index.html', {
            'form': form,
            'result': result,
            'recent_conversions': recent_conversions
        })


@require_http_methods(["POST"])
@csrf_exempt
def api_convert(request):
    """
    API endpoint for coordinate conversion.
    """
    try:
        data = json.loads(request.body)
        
        # Extract parameters
        conversion_type = data.get('conversion_type', 'cassini_to_utm')
        x = float(data['x'])
        y = float(data['y'])
        
        # Initialize converter
        converter = CassiniUTMConverter()
        
        # Set custom parameters if provided
        if 'parameters' in data:
            params = data['parameters']
            converter.set_parameters(
                params['a'], params['b'], 
                params['tx'], params['ty']
            )
        
        # Perform conversion
        if conversion_type == 'cassini_to_utm':
            result_x, result_y = converter.cassini_to_utm(x, y)
        else:
            result_x, result_y = converter.utm_to_cassini(x, y)
        
        # Save to history
        ConversionHistory.objects.create(
            conversion_type=conversion_type,
            input_x=x,
            input_y=y,
            output_x=result_x,
            output_y=result_y
        )
        
        return JsonResponse({
            'success': True,
            'input': {'x': x, 'y': y},
            'output': {'x': result_x, 'y': result_y},
            'conversion_type': conversion_type
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


class BatchConversionView(View):
    """
    View for batch coordinate conversion via CSV upload.
    """
    def get(self, request):
        form = BatchConversionForm()
        return render(request, 'converter/batch.html', {'form': form})
    
    def post(self, request):
        form = BatchConversionForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                conversion_type = form.cleaned_data['conversion_type']
                csv_file = form.cleaned_data['csv_file']
                
                # Read CSV content
                csv_content = csv_file.read().decode('utf-8')
                csv_reader = csv.DictReader(StringIO(csv_content))
                
                converter = CassiniUTMConverter()
                results = []
                
                for row in csv_reader:
                    try:
                        x = float(row['X'])
                        y = float(row['Y'])
                        
                        if conversion_type == 'cassini_to_utm':
                            result_x, result_y = converter.cassini_to_utm(x, y)
                        else:
                            result_x, result_y = converter.utm_to_cassini(x, y)
                        
                        results.append({
                            'input_x': x,
                            'input_y': y,
                            'output_x': result_x,
                            'output_y': result_y
                        })
                        
                        # Save to history
                        ConversionHistory.objects.create(
                            user=request.user if request.user.is_authenticated else None,
                            conversion_type=conversion_type,
                            input_x=x,
                            input_y=y,
                            output_x=result_x,
                            output_y=result_y
                        )
                        
                    except (ValueError, KeyError) as e:
                        messages.warning(request, f'Skipped invalid row: {row}')
                        continue
                
                if results:
                    messages.success(request, f'Successfully converted {len(results)} coordinate pairs.')
                    
                    # Create CSV response for download
                    response = HttpResponse(content_type='text/csv')
                    response['Content-Disposition'] = f'attachment; filename="converted_coordinates.csv"'
                    
                    writer = csv.writer(response)
                    if conversion_type == 'cassini_to_utm':
                        writer.writerow(['Input_X', 'Input_Y', 'UTM_Easting', 'UTM_Northing'])
                    else:
                        writer.writerow(['Input_Easting', 'Input_Northing', 'Cassini_X', 'Cassini_Y'])
                    
                    for result in results:
                        writer.writerow([
                            result['input_x'], result['input_y'],
                            result['output_x'], result['output_y']
                        ])
                    
                    return response
                else:
                    messages.error(request, 'No valid coordinates found in the CSV file.')
                    
            except Exception as e:
                messages.error(request, f'Error processing CSV file: {str(e)}')
        
        return render(request, 'converter/batch.html', {'form': form})


def history_view(request):
    """
    View conversion history.
    """
    if request.user.is_authenticated:
        conversions = ConversionHistory.objects.filter(user=request.user)
    else:
        conversions = ConversionHistory.objects.filter(user=None)[:50]
    
    return render(request, 'converter/history.html', {
        'conversions': conversions
    })


def about_view(request):
    """
    About page with documentation.
    """
    return render(request, 'converter/about.html')
