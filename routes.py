import osmnx as ox
import networkx as nx
import folium

def suggest_alternate_route(city='Delhi, India', start_addr='India Gate, Delhi', end_addr='Red Fort, Delhi', congested=False):
    G = ox.graph_from_place(city, network_type='drive')
    
    start = ox.geocode_to_gdf(start_addr).unary_union.centroid
    end = ox.geocode_to_gdf(end_addr).unary_union.centroid
    
    start_node = ox.nearest_nodes(G, start.x, start.y)
    end_node = ox.nearest_nodes(G, end.x, end.y)
    
    if congested:
        # Increase cost for demo
        for u, v, k, data in G.edges(keys=True, data=True):
            data['length'] *= 1.5  # 50% more cost
    
    route = nx.shortest_path(G, start_node, end_node, weight='length')
    
    m = ox.plot_route_folium(G, route)
    m.save('route_map.html')
    print("Alternate route map saved to 'route_map.html'. Open in browser.")

# Test: suggest_alternate_route(congested=True)