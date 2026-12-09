#### Script for making north polar stereographic maps with shading and line contours

import matplotlib.pyplot as plt
import geoviews as gv
import cartopy.crs as ccrs
import matplotlib.colors as colors
import matplotlib.path as mpath
import cartopy.feature as cfeature
import numpy as np
from cartopy.util import add_cyclic_point
from matplotlib.colors import BoundaryNorm
import xarray as xr

## for interactive plotting
import geoviews as gv
import hvplot.xarray
gv.extension('bokeh')

#### Parameters ####
## ax: Axis for plotting (ax object)
## lat = data latitude (numpy array)
## lon = data longitude (numpy array)
## var = shaded field (numpy array)
## var_cont = contour field (numpy array)
## region: Define domain (e.g. [-180,180,45,90])
## levels: levels for shaded field (list of floats)
## levels_cont: levels for line contours (list of floats)
## color_cont: color of contours (color string)
## cmap: colormap (cmap object)
## norm: True when a normalized colorbar is needed (boolean)
## circle: True when circular plot shape is desired (boolean)
## landmask: True when land mask is desired (boolean)
## odd_grid: True when plotting native grid with odd lat long values. For these, cyclical point is not needed. (boolean)
## interactive: True for interacive plotting (boolean)
## cb_orientation: Should be 'horizontal' or 'vertical'

#### Returns ####
## ax: axes object

## helper function to remove labels outside map boundary
def remove_labels_outside_map(fig, ax, labels):
    
    fig.canvas.draw()

    ## get label positions from figure
    for label in labels:
        xy_display = label.get_transform().transform(label.get_position())

        ## if the ax doesn't contain the label remove it
        if not ax.patch.contains_point(xy_display):
            label.remove()

def npole_map(ax, lat,lon,var,var_cont,region,levels,levels_cont,cont_labels,color_cont,cmap,norm,circle,landmask,odd_grid,interactive,cb_orientation):
    if interactive==True:

        ## convert to DataArray if numpy array supplied
        if not isinstance(var, xr.DataArray):

            var = xr.DataArray(
                var,
                coords={'latitude': lat, 'longitude': lon},
                dims=['latitude', 'longitude']
            )
        if not isinstance(var_cont, xr.DataArray):
            var_cont = xr.DataArray(
            var_cont,
            coords={'latitude': lat, 'longitude': lon},
            dims=['latitude', 'longitude']
            )

        p = var.hvplot(x='longitude',y='latitude',coastline=False,cmap=cmap,clim=(levels[0],levels[-1]),rasterize=True,frame_width=700,
                       frame_height=700,tools=['hover'],title='Interactive Polar Map')
        # SIC contours
        c = var_cont.hvplot.contour(x='longitude',y='latitude',levels=levels_cont,color=color_cont,line_width=2)

        return p * c
        
    if interactive==False:
        ## handle cyclical point
        if odd_grid==False:
            var, lon = add_cyclic_point(var,coord=lon)
            
            ## apply cyclical point to contours if present
            if var_cont is not None:
                var_cont, _ = add_cyclic_point(var_cont, coord=lon[:-1])
    
        ax.coastlines(linewidth=0.5)
        ax.set_extent(region,crs=ccrs.PlateCarree())
        ## If you want the plot to be circular
        if circle==True:
             theta  = np.linspace(0, 2*np.pi, 100)
             center = [0.5, 0.5]
             radius =  0.5
             verts  = np.vstack([np.sin(theta), np.cos(theta)]).T
             circle = mpath.Path(verts * radius + center)
             ax.set_boundary(circle, transform=ax.transAxes)
        
        if odd_grid==False:
            bnorm = BoundaryNorm(levels, ncolors=cmap.N)
            if norm == True:
                cf = ax.contourf(lon,lat,var,levels=levels,transform=ccrs.PlateCarree(),
                norm=bnorm,cmap=cmap)
            else:
                cf = ax.contourf(lon,lat,var,levels=levels,transform=ccrs.PlateCarree(),
                cmap=cmap)

            if var_cont is not None:
                c = ax.contour(lon,lat,var_cont,levels_cont,transform=ccrs.PlateCarree(),
                colors=color_cont,linewidths=2)
                ax.clabel(c,
                manual=[ccrs.NorthPolarStereo().transform_point(lon, lat, ccrs.PlateCarree()) 
                for lon, lat in cont_labels],
                fmt='%d',fontsize=15)
        if odd_grid==True:
            norm = BoundaryNorm(levels, ncolors=cmap.N)
            if norm == True:
                cf = ax.pcolormesh(lon,lat,var,transform=ccrs.PlateCarree(),
                norm=bnorm,cmap=cmap)
            else:
                cf = ax.pcolormesh(lon,lat,var,transform=ccrs.PlateCarree(),
                cmap=cmap)

            if var_cont is not None:
                c = ax.contour(lon,lat,var_cont,levels_cont,transform=ccrs.PlateCarree(),
                colors=color_cont,linewidths=2)
                if cont_labels is not None:
                    ax.clabel(c, manual=cont_labels,fmt='%d',fontsize=15)
                else:
                    ax.clabel(c,fmt='%d',fontsize=15)
        ## Add Colorbar
        if cb_orientation=="horizontal":
            cb = plt.colorbar(cf, orientation=cb_orientation,spacing='uniform',fraction=0.046, pad=0.04)
        elif cb_orientation=="vertical":
            cb = plt.colorbar(cf, orientation=cb_orientation,spacing='uniform',fraction=0.046, pad=0.04)
        cb.set_ticks(levels)
        cb.ax.tick_params(labelsize=22)
                
    if landmask == True:
        ax.add_feature(cfeature.LAND, zorder=50, facecolor="darkgray")
    
    ## Add lat and lon
    gl = ax.gridlines(crs=ccrs.PlateCarree(), draw_labels=False,
                  linewidth=1, color='k', alpha=0.5, linestyle='--')

    gl.xlabels_top = False # Disable top x-labels
    gl.ylabels_right = False # Disable right y-labels

    
    return ax