import numpy as np
import matplotlib.pyplot as plt
import util
import math
import config

#----------------------------------------------------- ALL SPLINE GLOBALS

#array of points
xpoints = []
ypoints = []
cxpoints = []
cypoints = []

calcPtsAr = []

v_global = []
omega_global = []
xar = []
yar = []
car = [] #curvature array
mar = [] #heading array 
t = 0.0

#----------------------------------------------------- ALL SPLINE CLASSES
class point:
    x = 0.0
    y = 0.0
    cx = 0.0
    cy = 0.0
    end = False
    
#----------------------------------------------------- ALL SPLINE FUNCS
def clearAll():
    global v, omega, xpoints, ypoints, cxpoints, cypoints, xar, yar, t
    v = 0.0 #tangential vel
    omega = 0.0 #angular vel

    #array of points
    xpoints = []
    ypoints = []
    cxpoints = []
    cypoints = []

    xar = []
    yar = []
    t = 0.0

def loadUserPos(poses): #loads the x and y coordinates into respective arrays (pos is a tuple, pygame format)
    for pos in poses: xpoints.append(pos[0]); ypoints.append(pos[1])
    
def loadCtrlPos(poses):
    for pos in poses: cxpoints.append(pos[0]); cypoints.append(pos[1])

def findX(point1, point2, t): #given 2 points, generate x values for the spline along the two points
    a1 = (2 * point1.x) + (-2 * point2.x) + (point1.cx) + (point2.cx)
    b1 = (-3 * point1.x) + (3 * point2.x) + (-2 * point1.cx) + (-1 * point2.cx)
    c1 = point1.cx
    d1 = point1.x
    return a1*(t**3) + b1*(t**2) + c1*(t) + d1

def findXDer(point1, point2, t, degree): #derivatives
    a1 = (2 * point1.x) + (-2 * point2.x) + (point1.cx) + (point2.cx)
    b1 = (-3 * point1.x) + (3 * point2.x) + (-2 * point1.cx) + (-1 * point2.cx)
    c1 = point1.cx
    d1 = point1.x
    
    if degree == 1:
        return 3*a1*(t**2) + 2*b1*t + c1
    elif degree == 2:
        return 6*a1*t + 2*b1

def findY(point1, point2, t): #given 2 points, generate x values for the spline along the two points
    a2 = (2 * point1.y) + (-2 * point2.y) + (point1.cy) + (point2.cy) 
    b2 = (-3 * point1.y) + (3 * point2.y) + (-2 * point1.cy) + (-1 * point2.cy)
    c2 = point1.cy
    d2 = point1.y
    
    return a2*(t**3) + b2*(t**2) + c2*(t) + d2

def findYDer(point1, point2, t, degree): #given 2 points, generate x values for the spline along the two points
    a2 = (2 * point1.y) + (-2 * point2.y) + (point1.cy) + (point2.cy) 
    b2 = (-3 * point1.y) + (3 * point2.y) + (-2 * point1.cy) + (-1 * point2.cy)
    c2 = point1.cy
    d2 = point1.y
    
    if degree == 1:
        return 3*a2*(t**2) + 2*b2*t + c2
    elif degree == 2:
        return 6*a2*t + 2*b2

def shiftCtrlPoints(): #only for visual stuff. Adds the ctrl vector to it's related point for a better visualisation.
    for i in range(len(cxpoints)):
        cxpoints[i] = xpoints[i] + cxpoints[i]
        cypoints[i] = ypoints[i] + cypoints[i]

def drawMPL(res): #draw matplotlib spline
    plt.figure(figsize=(10, 10))
    point1 = point()
    point2 = point()
    
    for i in range(len(xpoints)-1):
        
        t = np.linspace(0,1,num=res)
        point1.x = xpoints[i]
        point2.x = xpoints[i+1]
        point1.y = ypoints[i]
        point2.y = ypoints[i+1]
        point1.cx = cxpoints[i]
        point2.cx = cxpoints[i+1]
        point1.cy = cypoints[i]
        point2.cy = cypoints[i+1]
        xar = findX(point1, point2, t)
        yar = findY(point1, point2, t)
        # for j in range(len(xar)):
        #     print("[",xar[j],yar[j],end="]")
        plt.plot(xar,yar,'k',linewidth=2.0)
    
    plt.plot(xpoints,ypoints, 'b.', markersize = 10.0)
    plt.plot(cxpoints,cypoints, 'm.', markersize = 6.0)
    plt.xlabel('x')
    plt.ylabel('y')
    plt.show()

def calcPts(res):
    global car, mar
    car = []
    mar = []
    point1 = point()
    point2 = point()
    for i in range(len(xpoints)-1):
        #only sample the shared waypoint once
        for j in range(0 if i == 0 else 1, res + 1):
            t = j / res
            point1.x = xpoints[i]
            point2.x = xpoints[i+1]
            point1.y = ypoints[i]
            point2.y = ypoints[i+1]
            point1.cx = cxpoints[i]
            point2.cx = cxpoints[i+1]
            point1.cy = cypoints[i]
            point2.cy = cypoints[i+1]
            
            xar.append(findX(point1, point2, t))
            yar.append(findY(point1, point2, t))
            
            xFirstDer = findXDer(point1, point2, t, 1)
            xSecondDer = findXDer(point1, point2, t, 2)
            yFirstDer = findYDer(point1, point2, t, 1)
            ySecondDer = findYDer(point1, point2, t, 2)
            
            length = math.hypot(xFirstDer, yFirstDer)
            if length == 0:
                #a handle can be dragged onto its waypoint
                mar.append(None)
                car.append(0.0)
                continue

            kappa = (xFirstDer * ySecondDer - yFirstDer * xSecondDer) / length**3
            #swapping the axes also reverses the direction of a turn
            if config.flipXY:
                kappa = -kappa
                heading = math.atan2(xFirstDer, yFirstDer)
            else:
                heading = math.atan2(yFirstDer, xFirstDer)
            mar.append(math.degrees(heading))
            car.append(kappa)

    returnPoses = util.arToPos(xar, yar)
    for i in range(len(mar)):
        if mar[i] is None:
            start = max(i-1, 0)
            end = min(i+1, len(mar)-1)
            dx = xar[end] - xar[start]
            dy = yar[end] - yar[start]
            mar[i] = math.degrees(math.atan2(dx, dy) if config.flipXY else math.atan2(dy, dx))
    clearAll()
    return returnPoses

def writeToTxt(vel = False):
    global calcPtsAr
    origin_u = []
    if not vel:
        calcPtsAr = calcPts(50)
        return

    with open('../Robot/src/path_o.cpp', 'w') as txt:
        n = 0
        txt.write('#include "main.h" \n#include <vector> \nstd::vector<std::vector<double>> path = { \n')
        origin_u = calcPtsAr[0]
        for pos in calcPtsAr:
            # print(str(pos[0]))
            # print(origin_u)
            if not config.useHardOrigin: adj_pos = (pos[0] - origin_u[0], pos[1] - origin_u[1])
            else: adj_pos = (pos[0] - config.hardOrigin[0], pos[1] - config.hardOrigin[1])
            if config.flipXY:
                hold = [None, None]
                hold[0] = adj_pos[1]
                hold[1] = adj_pos[0]
                adj_pos = (hold[0], hold[1])
            entry = "{" + str(adj_pos[0]) + ", " + str(adj_pos[1]) + ", " + str(mar[n]) + ", " + str(v_global[n]) + ", " + str(omega_global[n]) + "},\n"
            # print(entry)
            txt.write(entry)
            n += 1
        txt.write("};")
    # elif vel == True:
    #     for pos in calcPts(50):
    #         entry = str(pos[0]) + " " + str(pos[1]) + " " + str(car[n]) + " " + str(v_global[n]) + " " + str(omega_global[n]) + "\n"
    #         txt.write(entry)
    #         n += 1


def calcVelocities(v_start, v_end, omega_start, omega_end):
    global v_global, omega_global
    if len(calcPtsAr) < 2:
        return

    v_global, omega_global = calcProfile(calcPtsAr, car, v_start, v_end, omega_start, omega_end)
    fixTimePlot(calcPtsAr, v_global, car, omega_global)
    writeToTxt(True)


def calcProfile(pts, c, v_start=0, v_end=0, omega_start=0, omega_end=0):
    v_max = 6000 #cm/s
    a_tan_max = 2971.8 #cm/s^2
    omega_max = 6 * 2 * math.pi #rad/s
    a_rad_max = 3 * 2 * math.pi #rad/s^2

    ds = []
    for i in range(len(pts)-1):
        dist = util.distance(pts[i], pts[i+1])
        if dist == 0:
            raise ValueError("Two consecutive samples have the same position")
        ds.append(dist)

    #omega = v * curvature, so tighter turns limit how fast we can drive
    v = []
    for kappa in c:
        if kappa == 0:
            v.append(v_max)
        else:
            v.append(min(v_max, omega_max / abs(kappa)))

    if not (0 <= v_start <= v[0] and 0 <= v_end <= v[-1]):
        raise ValueError("Start or end speed exceeds the path limits")
    if not (math.isclose(v_start*c[0], omega_start, abs_tol=1e-9) and
            math.isclose(v_end*c[-1], omega_end, abs_tol=1e-9)):
        raise ValueError("Endpoint angular velocities must match speed times curvature")
    v[0] = v_start
    v[-1] = v_end

    #slowing down for a turn can change how early we have to brake
    for count in range(2*len(pts)):
        for i in range(len(ds)):
            v[i+1] = min(v[i+1], math.sqrt(v[i]**2 + 2*a_tan_max*ds[i]))
        for i in range(len(ds)-1, -1, -1):
            v[i] = min(v[i], math.sqrt(v[i+1]**2 + 2*a_tan_max*ds[i]))

        changed = False
        for i in range(len(ds)):
            #dt = 2*ds / (v1 + v2)
            w1 = v[i] * c[i]
            w2 = v[i+1] * c[i+1]
            alpha = abs(w2 - w1) * (v[i] + v[i+1]) / (2*ds[i])
            if alpha <= a_rad_max * (1 + 1e-10):
                continue

            changed = True
            if w1 * w2 < 0:
                #when the turn changes direction both speeds contribute
                scale = math.sqrt(a_rad_max / alpha)
                v[i] *= scale
                v[i+1] *= scale
            else:
                #reduce just the faster turn until the change in omega fits
                a, b = i, i+1
                if abs(w1) > abs(w2):
                    a, b = b, a
                low = abs(v[a]*c[a] / c[b])
                high = v[b]
                for j in range(40):
                    mid = (low + high) / 2
                    dt = 2 * ds[i] / (v[a] + mid)
                    if abs(mid*c[b] - v[a]*c[a]) > a_rad_max * dt:
                        high = mid
                    else:
                        low = mid
                v[b] = low
        if not changed:
            break
    else:
        raise ValueError("Could not satisfy the acceleration limits")

    if not math.isclose(v[0], v_start) or not math.isclose(v[-1], v_end):
        raise ValueError("Could not maintain the requested endpoint speeds")

    omega = []
    for i in range(len(v)):
        omega.append(v[i] * c[i])
    return v, omega


def timeToAr(pts, v):
    t_ar = [0.0]
    for i in range(len(pts)-1):
        ds = util.distance(pts[i], pts[i+1])
        dt = 2 * ds / (v[i] + v[i+1])
        t_ar.append(t_ar[-1] + dt)
    return t_ar


def fixTimePlot(pts, v, c, o):
    t_ar = timeToAr(pts, v)
        
    fig, axes = plt.subplots(3, sharex=True, figsize=(8, 7), layout="constrained")
    for ax, data, label in zip(axes, [v, o, c], ["Speed (cm/s)", "Angular velocity (rad/s)", "Curvature (1/cm)"]):
        ax.plot(t_ar, data, ".-", markersize=3)
        ax.set_ylabel(label)
        ax.grid(alpha=0.25)
    axes[2].set_xlabel("Time (s)")
    plt.show()
