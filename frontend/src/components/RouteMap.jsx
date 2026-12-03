import { useEffect } from "react";
import {
  MapContainer,
  TileLayer,
  Polyline,
  CircleMarker,
  Tooltip,
  useMap,
} from "react-leaflet";
import "leaflet/dist/leaflet.css";

// Space (px) kept between the route and the map edge when fitting it on screen.
const FIT_PADDING = [24, 24];

// MapContainer only reads its `bounds` prop once, on mount. This child refits
// the map whenever a new search returns different bounds.
function FitBounds({ bounds }) {
  const map = useMap();
  useEffect(() => {
    map.fitBounds(bounds, { padding: FIT_PADDING });
  }, [map, bounds]);
  return null;
}

// The route drawn on an OpenStreetMap base map. OSM tiles need no API key,
// so the MapQuest key still never reaches the browser: the shape and the
// coordinates come from our Flask backend.
export default function RouteMap({ route }) {
  const shape = route.shape_points || [];
  // No shape (MapQuest returned none): show nothing rather than an empty map.
  if (shape.length === 0) return null;

  // Prefer MapQuest's bounding box; fall back to the shape itself.
  const bounds = route.bounding_box || shape;

  return (
    <div className="route-map">
      <MapContainer
        bounds={bounds}
        boundsOptions={{ padding: FIT_PADDING }}
        scrollWheelZoom={false}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <FitBounds bounds={bounds} />
        {/* Colours are set in App.css through these class names, so the map
            uses the same palette tokens as the rest of the page. */}
        <Polyline positions={shape} pathOptions={{ className: "route-line" }} />
        {route.origin_coords && (
          <CircleMarker
            center={route.origin_coords}
            radius={7}
            pathOptions={{ className: "route-pin start" }}
          >
            <Tooltip>Start: {route.origin}</Tooltip>
          </CircleMarker>
        )}
        {route.destination_coords && (
          <CircleMarker
            center={route.destination_coords}
            radius={7}
            pathOptions={{ className: "route-pin end" }}
          >
            <Tooltip>Destination: {route.destination}</Tooltip>
          </CircleMarker>
        )}
      </MapContainer>
    </div>
  );
}
