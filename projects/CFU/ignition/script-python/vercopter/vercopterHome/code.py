PARTS = [None, "mainRotor", "airframe", "tailRotor", "landingGear",
         "fuselage", "landingGear", "transmission", "powerplant", None, "labels"]

LABELS = ["mainRotor", "fuselage", "airframe", "tailRotor",
          "transmission", "powerplant", "landingGear"]
          

def eventElement(elementIndexPath):
	"""
	11/11/26 by Isabel Sizemore 
	
	This function will return the elementname that the user clicked on
	elementIndexPath is a list [0,1,0] in the SVG in drawings, the 1 in 
	this case represents the corresponding part in the drawing and the function will return mainRotor
	
	1- mainRotor
	2- airframe
	3- tailRotor
	4- landingGearRear
	5- fuselage
	6- landingGearRear
	7- transmission
	8- powerplant
	9- leaders (one line per label same order as labels, going clockwise around starting with main rotor)
	10 - labels (box + text per label, so index // 2)
	
	"""
	addr = list(elementIndexPath)
	
	if len(addr) < 2 or addr[1] == 0:
		return None
	else :
		if addr[0] == 2 and len(addr) == 2:
			idx = addr[1] // 2
			return LABELS[idx]
		elif addr [1] == 9:
			return LABELS[addr[2]]
		else:
			return PARTS[addr[1]]