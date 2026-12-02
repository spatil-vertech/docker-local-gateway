PARTS = [None, None, None, None, "internetTraffic", "edgeRouters", "firewalls",
			"coreSwitches", "overheadFiberTrays", None, "serverRacks", "storageRacks",
			"networkRacks", None, None, None, "powerSystems", "coolingSystems", "monitoringAndControl",
			None, "dataFlow", "whyBuiltThisWay"]
          

def eventElement(elementIndexPath):
	"""
	12/1/26 by Isabel Sizemore 
	
	This function will return the elementname that the user clicked on
	elementIndexPath is a list [x,x,x] or [x,x,x,x], the 1 index in
	this case represents the corresponding part in the drawing and the function will return
	the corresponding part in the parts array. Corresponding to how the elements are layed out in the drawing
	
	4- internetTraffic
	5- edgeRouters
	6- firewalls
	7- coreSwitches
	8- overheadFiberTrays 
	10- severRacks
	11- storageRacks
	12- networkRacks
	16- powerSystems
	17- coolingSystems
	18- monitoring and controls
	20- data flow 
	21- whyBuiltThisWay
	
	"""
	addr = list(elementIndexPath)

	if len(addr) < 2 or addr[1] == 0:
		return None
	else :
		return PARTS[addr[1]]
		
		