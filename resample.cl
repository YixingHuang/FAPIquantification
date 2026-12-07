const sampler_t samplerA = CLK_NORMALIZED_COORDS_FALSE | CLK_ADDRESS_CLAMP         | CLK_FILTER_LINEAR;
kernel void resample3D(read_only image3d_t vol, write_only image3d_t output, int sx, int sy, int sz, float input_spacing_x, float input_spacing_y, float input_spacing_z, float inputx, float inputy, float inputz, float output_spacing_x, float output_spacing_y, float output_spacing_z, float outputx, float outputy, float outputz)
{
	int k = get_global_id(0);
	int j = get_global_id(1);
	int i = get_global_id(2);
	
	if (i >= sx || j >= sy || k >= sz){
		return;
	}
	float i2 = ((outputx + i * output_spacing_x) - inputx)/input_spacing_x;
	float j2 = ((outputy + j * output_spacing_y) - inputy)/input_spacing_y;
	float k2 = ((outputz + k * output_spacing_z) - inputz)/input_spacing_z;
	int4 pos1 = (int4)(k, j, i, 0);
	float4 pos = (float4)(k2, j2, i2, 0);
	float val = read_imagef(vol, samplerA, pos).x;
	//float val = 1.0f;
	write_imagef(output, pos1, val);
}

 kernel void getFibrosisMask(read_only image3d_t vol, read_only image3d_t lung_mask, write_only image3d_t output, int sx, int sy, int sz, float threshold)
{
	int k = get_global_id(0);
	int j = get_global_id(1);
	int i = get_global_id(2);
	
	if (i >= sx || j >= sy || k >= sz){
		return;
	}
	int4 pos1 = (int4)(k, j, i, 0);
	float val = read_imagef(vol, pos1).x;
	float lung = read_imagef(lung_mask, pos1).x;
	float mask  = 0;
	if (val > threshold && lung > 0)
		mask = 1;
	write_imagef(output, pos1, mask);
}
