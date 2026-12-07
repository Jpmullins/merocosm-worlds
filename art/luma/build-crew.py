"""Author the LUMA crew, flexible skin weights, and reusable action library."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Vector

sys.dont_write_bytecode = True
source = Path(__file__).resolve().parent
spec = spec_from_file_location('luma_kit', source / 'build-kit.py')
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
output = source.parent.parent / 'public' / 'character-assets'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 97
armature = None
parts = []


def paint(name, color, roughness=.55, metal=0, glow=0):
    return kit.material(name, color, roughness, metal, glow)


def bind(obj, influences):
    parts.append(obj)
    for name, weights in influences.items():
        group = obj.vertex_groups.new(name=name)
        for weight, indices in weights.items():
            if weight:
                group.add(indices, weight, 'REPLACE')
    return obj


def rigid(obj, bone):
    return bind(obj, {bone: {1: list(range(len(obj.data.vertices)))}})


def shell(name, levels, material, weights, sides=24):
    """Loft softly shaped horizontal rings with station-specific deformation."""
    vertices = [(x + width*cos(tau*i/sides), y + depth*sin(tau*i/sides), z)
                for x, y, z, width, depth in levels for i in range(sides)]
    faces = [tuple(reversed(range(sides)))]
    for section in range(len(levels) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            start = section*sides
            faces.append((start+i, start+j, start+sides+j, start+sides+i))
    faces.append(tuple(range((len(levels)-1)*sides, len(levels)*sides)))
    obj = kit.mesh(name, vertices, faces, material)
    if name in ('Tapered helmet shell', 'Tailored torso and collar', 'Tapered canvas sleeve',
                'Compliant upper boot and toebox', 'Tapered flight trousers', 'Soft hem cuff'):
        smooth = obj.modifiers.new('Continuous tailoring', 'SUBSURF')
        smooth.levels = 1
    groups = {}
    for i, level in enumerate(weights):
        if isinstance(level, str):
            level = {level: 1}
        for bone, weight in level.items():
            groups.setdefault(bone, {}).setdefault(weight, []).extend(range(i*sides, (i+1)*sides))
    return bind(obj, groups)


def tube(name, coords, radius, material, bone, count=7):
    points = [Vector(p) for p in coords]
    vertices = []
    for i, line in enumerate(points):
        tangent = (points[min(i+1, len(points)-1)] - points[max(i-1, 0)]).normalized()
        side = tangent.cross(Vector((.19, 1, .061))).normalized()
        up = tangent.cross(side).normalized()
        r = radius if isinstance(radius, (int, float)) else radius[i]
        vertices.extend(line + r*(side*cos(tau*j/count) + up*sin(tau*j/count)) for j in range(count))
    faces = [(i*count+j, i*count+(j+1)%count, (i+1)*count+(j+1)%count, (i+1)*count+j)
             for i in range(len(points)-1) for j in range(count)]
    faces.extend([tuple(reversed(range(count))), tuple(range((len(points)-1)*count, len(points)*count))])
    return rigid(kit.mesh(name, vertices, faces, material), bone)


def profile(name, x, y, z, width, height, depth, radius, material, bone, edge=.018):
    outline = [(u+x, v) for u, v in kit.rounded_outline(width, height, radius, z)]
    obj = kit.profile(name, outline, y, depth, material, edge)
    if edge:
        obj.modifiers['Soft edge'].segments = 2
    return rigid(obj, bone)


def mark(text, center, size, material, bone, reverse=False):
    bpy.ops.object.text_add(location=center, rotation=(pi/2, 0, pi if reverse else 0))
    obj = bpy.context.object
    obj.name = text
    obj.data.body, obj.data.size, obj.data.extrude = text, size, .0007
    obj.data.space_character = 1.24
    bpy.ops.object.convert(target='MESH')
    obj.data.materials.append(material)
    rigid(obj, bone)


def skeleton(name, costume=None):
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name, parent, head, tail):
        obj = data.edit_bones.new(name)
        obj.head, obj.tail = head, tail
        obj.align_roll(Vector((0, 1, 0)))
        obj.use_deform = name != 'Root'
        if parent:
            obj.parent = data.edit_bones[parent]
        return obj
    bone('Root', None, (0, 0, 0), (0, 0, .20))
    bone('Pelvis', 'Root', (0, 0, 1.14), (0, 0, 1.40))
    bone('Spine', 'Pelvis', (0, 0, 1.40), (0, 0, 1.59))
    bone('Chest', 'Spine', (0, 0, 1.59), (0, 0, 1.86))
    bone('Head', 'Chest', (0, 0, 1.94), (0, 0, 2.44))
    if costume == 'courier':
        bone('CarryLoad', 'Root', (0, -.474, 1.306), (0, -.474, 1.48))
    for side, tag in [(-1, 'L'), (1, 'R')]:
        bone('UpperArm'+tag, 'Chest', (.403*side, 0, 1.805), (.510*side, -.005, 1.45))
        bone('LowerArm'+tag, 'UpperArm'+tag, (.510*side, -.005, 1.45), (.558*side, -.025, 1.144))
        bone('Fist'+tag, 'LowerArm'+tag, (.558*side, -.025, 1.144), (.556*side, -.036, 1.028))
        bone('Fingers'+tag, 'Fist'+tag, (.556*side, -.036, 1.028), (.55*side, -.048, .965))
        bone('Thigh'+tag, 'Pelvis', (.177*side, .007, 1.171), (.187*side, -.021, .649))
        bone('Shin'+tag, 'Thigh'+tag, (.187*side, -.021, .649), (.199*side, .003, .203))
        bone('Boot'+tag, 'Shin'+tag, (.199*side, .003, .203), (.199*side, -.10, .048))
        bone('Eye'+tag, 'Head', (.123*side, -.255, 2.225), (.123*side, -.255, 2.281))
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front = True
    return rig


def character(label, colors, code, badge_side=1, costume=None):
    global armature, parts
    bpy.ops.object.select_all(action='DESELECT')
    armature, parts = skeleton(label, costume), []
    cloth = paint(label+' canvas', colors[0], .82)
    inset = paint(label+' shaded textile panels', colors[1], .74)
    highlight = paint(label+' contrast panels', colors[2], .61)
    thread = paint(label+' garment seams', colors[3], .85)
    porcelain = paint('Satin ivory ceramic', 'F0E9D7', .32, .10)
    cream = paint('Soft warm aluminum', 'C5A785', .37, .43)
    sole = paint('Marine grip elastomer', '213842', .82)
    glass = paint('Blue-black optical glass', '142F39', .19, .21)
    dark = paint('Dark inner visor collar', '26494D', .50, .12)
    light = paint('Diffused optical phosphor', 'A0FFF1', .25, glow=1.25)
    amber = paint('Soft apricot indicator', 'FFCC91', .31, glow=.79)

    shell('Tailored torso and collar', [
        (0,.028,1.117,.316,.165), (0,.021,1.19,.328,.173), (0,.014,1.30,.303,.172),
        (0,.009,1.43,.281,.166), (0,.004,1.58,.319,.184), (0,.009,1.70,.369,.191),
        (0,.019,1.81,.376,.178), (0,.021,1.88,.263,.141), (0,.016,1.928,.163,.126),
    ], cloth, ['Pelvis','Pelvis','Pelvis',{'Pelvis':.48,'Spine':.52},{'Spine':.36,'Chest':.64},'Chest','Chest','Chest','Chest'], 32)
    shell('Soft hem cuff', [(0,.024,1.107,.324,.179), (0,.021,1.122,.339,.190),
                          (0,.018,1.174,.343,.193), (0,.016,1.219,.328,.180)], inset, ['Pelvis']*4)
    shell('Rib knit collar', [(0,.011,1.892,.159,.126), (0,.010,1.916,.17,.132),
                            (0,.011,1.989,.149,.113), (0,.012,2.01,.141,.107)], inset, ['Chest','Chest','Head','Head'])
    for j in range(3):
        coords = [(.164*cos(tau*i/24), .013+.127*sin(tau*i/24), 1.920+j*.016) for i in range(25)]
        tube('Collar rib', coords, .005, thread, 'Chest')
    # Offset seams follow the loft, with a soft zipper pull and stitched chest pocket.
    tube('Chest zipper rail', [(0,-.133,1.893),(.003,-.178,1.805),(.008,-.192,1.702),(.006,-.185,1.576)], .009, inset, 'Chest')
    profile('Zipper pull', .009,-.198,1.778,.036,.066,.017,.014,cream,'Chest',.006)
    tube('Lower jacket zipper', [(.006,-.185,1.58),(.007,-.168,1.49),(.007,-.167,1.42)], .008, inset, 'Spine')
    tube('Hem zipper', [(.007,-.168,1.424),(.008,-.169,1.287),(.008,-.173,1.175)], .007, inset, 'Pelvis')
    for side in (-1,1):
        tube('Swept upper sleeve seam', [(side*.102,-.151,1.862),(side*.206,-.146,1.839),(side*.281,-.115,1.827),(side*.335,-.077,1.804)], .006, thread, 'Chest')
    profile('Inset identification textile', badge_side*.177,-.167,1.685,.193,.134,.048,.033,highlight,'Chest')
    mark('LUMA', (badge_side*.177-.067,-.194,1.696),.045,sole,'Chest')
    mark(code, (badge_side*.177-.065,-.194,1.648),.033,sole,'Chest')
    profile('Folded radio pocket', -badge_side*.205,-.153,1.614,.156,.147,.050,.035,inset,'Chest')
    tube('Stitched pocket edge', [(-badge_side*.267,-.176,1.66),(-badge_side*.213,-.183,1.681),(-badge_side*.152,-.180,1.674)], .006, thread, 'Chest')
    profile('Dorsal diagnostic dock', .0,.186,1.674,.33,.29,.075,.088,inset,'Chest')
    profile('Dorsal ceramic cap', 0,.224,1.674,.253,.212,.052,.066,porcelain,'Chest')
    for j in range(3):
        rigid(kit.box('Dorsal heat vent', (0,.251,1.623+j*.041),(.168,.019,.018),dark,.007),'Chest')

    shell('Tapered helmet shell', [
        (0,.017,1.984,.145,.112), (0,.010,2.008,.197,.150), (0,.006,2.062,.241,.190),
        (0,.012,2.13,.282,.215), (0,.017,2.226,.299,.231), (0,.024,2.335,.276,.208),
        (0,.027,2.435,.217,.174), (0,.027,2.486,.116,.108), (0,.029,2.495,.045,.047)
    ], porcelain, ['Head']*9, 40)
    profile('Inset rubber visor gasket', 0,-.185,2.221,.526,.292,.104,.116,dark,'Head',.028)
    profile('Optical display glass', 0,-.243,2.221,.476,.246,.047,.103,glass,'Head',.018)
    tube('Porcelain brow line', [(-.197,-.215,2.337),(-.109,-.244,2.368),(.031,-.249,2.373),(.170,-.232,2.35)], .009, porcelain, 'Head')
    tube('Friendly status arc', [(-.061,-.268,2.158),(-.028,-.276,2.145),(0,-.277,2.143),
                               (.034,-.275,2.147),(.064,-.268,2.161)], .006, cream, 'Head')
    for side, tag in [(-1,'L'), (1,'R')]:
        profile('Rounded optical pixels', side*.123,-.270,2.225,.095,.074,.020,.036,light,'Eye'+tag,.008)
        profile('Amber cheek indicator', side*.179,-.262,2.171,.032,.012,.011,.006,amber,'Head',.004)
        rigid(kit.disc('Bronze helmet hinge', (side*.275,.016,2.236),.093,.051,cream,(0,pi/2,0)), 'Head')
        rigid(kit.disc('Quiet earpiece enamel', (side*.306,.016,2.236),.074,.026,highlight,(0,pi/2,0)), 'Head')
        rigid(kit.disc('Circular port detail', (side*.323,.016,2.236),.038,.010,dark,(0,pi/2,0)), 'Head')
    tube('Rear helmet split seam', [(-.15,.157,2.389),(-.09,.211,2.339),(0,.243,2.268),(.09,.212,2.213),(.148,.169,2.188)], .008, cream, 'Head')

    for side, tag in [(-1,'L'), (1,'R')]:
        upper, lower, fist, fingers = ('UpperArm'+tag, 'LowerArm'+tag, 'Fist'+tag, 'Fingers'+tag)
        shell('Tapered canvas sleeve', [
            (.550*side,-.019,1.162,.080,.072),(.547*side,-.016,1.216,.096,.092),(.532*side,.003,1.332,.108,.102),
            (.511*side,.013,1.414,.109,.111),(.496*side,.022,1.466,.109,.112),(.474*side,.018,1.535,.123,.119),
            (.450*side,.020,1.642,.143,.130),(.417*side,.013,1.757,.148,.132),(.394*side,.013,1.838,.101,.098),
            (.378*side,.012,1.866,.044,.047)
        ], cloth, [lower,lower,lower,{upper:.25,lower:.75},{upper:.52,lower:.48},{upper:.88,lower:.12},upper,upper,upper,upper], 24)
        shell('Layered elbow sleeve seaming', [
            (.546*side,-.018,1.153,.078,.074),(.549*side,-.017,1.167,.087,.078),
            (.548*side,-.015,1.210,.096,.09),(.546*side,-.014,1.218,.094,.089),
        ], inset, [lower]*4)
        tube('Raised soft shoulder piping', [(side*.524,-.067,1.731),(side*.476,-.099,1.782),
                 (side*.428,-.102,1.814),(side*.379,-.077,1.833)], .009, thread, upper)
        profile('Shoulder weave patch', side*.458,-.104,1.704,.124,.126,.035,.028,highlight,upper)
        if side < 0:
            profile('Wrist computer gasket', side*.547,-.105,1.277,.127,.153,.046,.037,dark,lower)
            profile('Wrist computer display', side*.547,-.135,1.279,.091,.115,.020,.023,glass,lower)
            for bar in range(3):
                rigid(kit.box('Wrist display signal bar', (side*.547,-.147,1.250+.022*bar),
                              (.045-.006*bar,.008,.009),light,.003),lower)
        else:
            tube('Utility sleeve work stripe', [(side*.480,-.071,1.328),(side*.519,-.106,1.297),(side*.579,-.094,1.278)], .009, highlight, lower)
        shell('Gloved palm', [
            (.556*side,-.034,1.007,.058,.044),(.558*side,-.032,1.032,.075,.057),(.559*side,-.024,1.108,.077,.053),
            (.558*side,-.021,1.151,.056,.043),
        ], sole, [{fingers:.58,fist:.42},fist,fist,fist], 22)
        for j in range(4):
            x = side*(.509+.023*j)
            tube('Jointed fingertip', [(x,-.046,1.037),(x+.005*side,-.058,1.001),(x+.001*side,-.074,.973+abs(1.5-j)*.011)],
                 [.0165,.0175,.0115], porcelain, fingers, 7)
        tube('Separate ceramic thumb', [(side*.499,-.036,1.108),(side*.484,-.057,1.078),(side*.495,-.084,1.055)], [.024,.023,.018], porcelain, fist)
        profile('Molded glove back',side*.558,-.075,1.093,.097,.069,.021,.024,porcelain,fist,.008)

        thigh, shin, boot = 'Thigh'+tag, 'Shin'+tag, 'Boot'+tag
        shell('Tapered flight trousers', [
            (.201*side,.012,.179,.094,.098),(.197*side,.010,.26,.109,.112),(.196*side,.019,.413,.112,.122),
            (.188*side,.005,.552,.117,.131),(.184*side,-.006,.648,.131,.133),(.174*side,.012,.763,.140,.146),
            (.171*side,.024,.914,.158,.159),(.156*side,.026,1.089,.174,.166),(.143*side,.026,1.188,.148,.158),
            (.142*side,.024,1.240,.128,.145)
        ], inset, [shin,shin,shin,{thigh:.20,shin:.80},{thigh:.55,shin:.45},{thigh:.92,shin:.08},thigh,thigh,
                   {thigh:.38,'Pelvis':.62},'Pelvis'], 24)
        profile('Curved protective knee piece',side*.185,-.129,.635,.182,.162,.051,.056,cloth,shin,.013)
        tube('Knee garment stitch', [(side*.098,-.138,.615),(side*.142,-.159,.590),(side*.225,-.157,.590),(side*.269,-.131,.617)], .006, thread, shin)
        profile('Hip cargo pocket',side*.217,-.129,.897,.180,.216,.052,.043,cloth,thigh)
        profile('Cargo pocket flap',side*.216,-.156,.976,.155,.053,.034,.022,highlight,thigh,.009)
        shell('Compliant upper boot and toebox', [
            (.198*side,-.091,.025,.139,.226),(.198*side,-.097,.066,.143,.224),(.197*side,-.091,.103,.135,.205),
            (.199*side,-.055,.154,.117,.159),(.198*side,-.010,.208,.104,.104),(.198*side,.004,.246,.099,.099),
        ], porcelain, [boot,boot,boot,boot,{boot:.73,shin:.27},{boot:.45,shin:.55}], 26)
        shell('Molded boot outsole', [
            (.198*side,-.091,.003,.133,.216),(.198*side,-.095,.014,.146,.226),
            (.198*side,-.097,.038,.145,.226),(.198*side,-.094,.053,.141,.222),
        ], sole, [boot]*4, 26)
        for j in range(2):
            points = [(side*.199-.079,-.166+.055*j,.134+.025*j),(side*.199,-.171+.055*j,.151+.028*j),
                      (side*.199+.079,-.166+.055*j,.134+.025*j)]
            tube('Flexible instep fastener', points,.012, highlight, boot)

    if costume:
        costume_details(costume, (cloth,inset,highlight,thread,porcelain,cream,sole,glass,light,amber))

    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target='MESH')
    for obj in bpy.context.selected_objects:
        obj.data.validate(clean_customdata=False)
        unweighted = [v.index for v in obj.data.vertices if not any(group.weight > 0 for group in v.groups)]
        if unweighted:
            obj.vertex_groups[0].add(unweighted, 1, 'REPLACE')
    bpy.ops.object.join()
    mesh = bpy.context.object
    mesh.name = label+' skinned mesh'
    mesh.parent = armature
    deform = mesh.modifiers.new('LUMA crew skin', 'ARMATURE')
    deform.object = armature
    deform.use_deform_preserve_volume = True
    return armature, mesh


def costume_details(costume, colors):
    cloth,inset,trim,thread,porcelain,bronze,sole,glass,light,amber = colors

    def case_box(name,center,size,material,bone,edge=.024):
        return rigid(kit.box(name,center,size,material,edge),bone)

    if costume == 'courier':
        shell('Courier hood in soft weatherproof cloth', [
            (0,.033,2.122,.281,.218),(0,.036,2.200,.311,.232),(0,.036,2.328,.297,.217),
            (0,.038,2.423,.261,.187),(0,.048,2.508,.156,.130),(0,.051,2.521,.089,.086),
        ], cloth, ['Head']*6, 36)
        tube('Bound courier hood brow seam', [(-.248,-.120,2.281),(-.218,-.199,2.342),
             (-.117,-.245,2.387),(0,-.247,2.406),(.126,-.232,2.385),(.231,-.174,2.323)], .020, trim,'Head')
        for side in (-1,1):
            profile('Woven shoulder strap keeper',side*.254,-.133,1.816,.104,.098,.031,.021,trim,'Chest',.008)
        tube('Diagonal canvas courier harness', [(-.271,-.145,1.835),(-.127,-.205,1.74),
            (.018,-.214,1.646),(.163,-.197,1.561),(.233,-.162,1.517)], .026, sole,'Chest',10)
        tube('Harness lower belt',[(.230,-.161,1.519),(.265,-.171,1.438),(.293,-.148,1.347)],.025,sole,'Spine')
        profile('Forged pack strap buckle',.129,-.213,1.598,.068,.058,.031,.015,bronze,'Chest',.011)
        profile('Waxed canvas cargo satchel',.258,.227,1.504,.426,.512,.228,.114,inset,'Spine',.042)
        profile('Envelope flap on courier satchel',.258,.352,1.602,.392,.268,.053,.085,cloth,'Spine',.025)
        for x in (.118,.397):
            profile('Apricot strap on the satchel',x,.384,1.557,.046,.167,.017,.013,trim,'Spine',.007)
            profile('Flush pack release',x,.393,1.491,.039,.043,.015,.010,bronze,'Spine',.006)
        mark('POST',(.316,.391,1.63),.045,porcelain,'Spine',reverse=True)
        profile('Side gusset with zipper pull',.405,-.007,1.210,.173,.234,.124,.051,cloth,'Pelvis',.027)
        tube('Reflective cuff piping', [(-.615,-.047,1.195),(-.573,-.104,1.195),(-.500,-.075,1.195)],
             .010, amber, 'LowerArmL')

        bone = 'CarryLoad'
        case_box('Foam-edged specimen case',(0,-.491,1.295),(.579,.383,.276),porcelain,bone,.052)
        case_box('Continuous cargo seal',(0,-.491,1.386),(.586,.390,.030),sole,bone,.012)
        case_box('Raised apricot specimen lid',(0,-.491,1.443),(.571,.375,.097),trim,bone,.036)
        for side in (-1,1):
            x = side*.177
            case_box('Recessed case latch',(x,-.682,1.401),(.095,.026,.080),sole,bone,.016)
            case_box('Closed champagne case latch',(x,-.699,1.403),(.062,.026,.057),bronze,bone,.011)
            tube('Recessed textile side handle',[(side*.273,-.562,1.392),(side*.338,-.545,1.407),
                 (side*.338,-.433,1.407),(side*.273,-.415,1.392)],.022,sole,bone,9)
        profile('Recessed field sample mark',0,-.683,1.292,.201,.071,.013,.018,cloth,bone,.006)
        mark('SAMPLE',(-.080,-.700,1.278),.043,porcelain,bone)
        for x in (-.069,0,.069):
            case_box('Top molded cargo anti-skid panel',(x,-.479,1.490),(.035,.215,.011),porcelain,bone,.004)
    else:
        shell('Wide rain-resistant hood crown', [
            (0,.039,2.175,.295,.222),(0,.044,2.250,.309,.239),(0,.052,2.329,.296,.231),
            (0,.066,2.423,.258,.197),(0,.066,2.479,.177,.151),(0,.057,2.504,.111,.109),(0,.053,2.512,.045,.049),
        ], cloth, ['Head']*6,36)
        shell('Swept guide sun hood brim', [
            (0,-.041,2.340,.371,.299),(0,-.049,2.357,.421,.341),(0,-.044,2.388,.397,.325),
            (0,-.030,2.410,.344,.285),(0,-.015,2.424,.273,.245)
        ], trim, ['Head']*5,40)
        for side in (-1,1):
            tube('Stitched fabric hood panel', [(side*.148,.197,2.407),(side*.191,.218,2.350),
                 (side*.224,.205,2.270),(side*.235,.169,2.183)], .010, thread,'Head')
        shell('Folded waterproof scarf', [
            (0,.013,1.866,.194,.146),(0,.019,1.88,.233,.162),(0,.011,1.923,.220,.162),
            (0,.008,1.983,.176,.142),(0,.017,2.010,.156,.119),
        ], trim, ['Chest']*5,32)
        for j in range(2):
            tube('Embroidered guide collar stripes', [(-.182,-.057,1.888+j*.027),(-.096,-.147,1.899+j*.027),
                 (.044,-.165,1.906+j*.027),(.148,-.104,1.934+j*.020)], .008, thread,'Chest')
        case_box('Folded field map wallet',(.279,-.113,1.479),(.194,.105,.238),trim,'Spine',.036)
        case_box('Transparent inner waterproof map sleeve',(.279,-.173,1.479),(.153,.016,.178),glass,'Spine',.013)
        for row,length in enumerate((.083,.058,.088,.070)):
            case_box('Field map contour inlay',(.277,-.184,1.435+row*.032),(length,.008,.009),light,'Spine',.002)
        profile('Guide radio on the hip',-.294,.131,1.212,.168,.253,.124,.054,inset,'Pelvis',.024)
        tube('Rounded loop antenna', [(-.349,.188,1.306),(-.383,.188,1.426),
             (-.355,.164,1.462),(-.318,.159,1.285)], .014, sole, 'Pelvis', 8)
        case_box('Amber radio reception pin',(-.289,.061,1.268),(.059,.016,.034),amber,'Pelvis',.006)


def clips(rig, costume=None):
    """Drive the same armature with sampled, named actions and stable rest poses."""
    data = rig.animation_data_create()
    data.use_nla = False
    basis = {bone.name: bone.bone.matrix_local.to_quaternion() for bone in rig.pose.bones}
    def orient(bone, aim):
        head = bone.head.copy()
        original = bone.matrix.to_quaternion()
        forward = (bone.tail - head).normalized()
        rotation = forward.rotation_difference((aim - head).normalized()) @ original
        pose = Matrix.Translation(head) @ rotation.to_matrix().to_4x4()
        bone.rotation_quaternion = rig.convert_space(pose_bone=bone, matrix=pose, from_space='POSE', to_space='LOCAL').to_quaternion()
        bpy.context.view_layer.update()

    def reach_wrist(tag, wrist, elbow_direction):
        upper, lower = rig.pose.bones['UpperArm'+tag], rig.pose.bones['LowerArm'+tag]
        head = upper.head.copy()
        heading = wrist - head
        a, b = upper.bone.length, lower.bone.length
        length = min(a+b-.015, max(abs(a-b)+.05, heading.length))
        heading.normalize()
        shoulder_to_elbow = (a*a + length*length - b*b) / (2*length)
        outward = (elbow_direction - heading * elbow_direction.dot(heading)).normalized()
        elbow = head + heading*shoulder_to_elbow + outward*max(0, a*a-shoulder_to_elbow**2)**.5
        orient(upper, elbow)
        orient(lower, head + heading*length)

    def sample(frame, rotations, blink=1, bounce=0, console=None, panel=None, carrying=False, guide=0):
        for bone in rig.pose.bones:
            name = bone.name
            bone.rotation_mode = 'QUATERNION'
            local = basis[name]
            bone.rotation_quaternion = local.inverted() @ Euler(rotations.get(name, (0,0,0))).to_quaternion() @ local
            if name.startswith('Eye'):
                bone.scale = (1,blink,1)
                bone.keyframe_insert(data_path='scale', frame=frame, group=name)
            if name == 'CarryLoad':
                bone.scale = (1,1,1) if carrying else (.001,.001,.001)
                bone.keyframe_insert(data_path='scale', frame=frame, group=name)
            if name == 'Root':
                bone.location = local.inverted() @ Vector((0,0,bounce))
                bone.keyframe_insert(data_path='location', frame=frame, group=name)
        def tap_at(contact, wrist):
            arm_plane = Vector((.92, .14, -.71))
            reach_wrist('R', wrist, arm_plane)
            for _ in range(5):
                correction = contact - rig.pose.bones['FingersR'].tail
                if correction.length < .008:
                    break
                wrist += correction*.66
                reach_wrist('R', wrist, arm_plane)
        if console is not None or panel is not None or carrying or guide:
            bpy.context.view_layer.update()
        if console is not None:
            tap, reviewing = console
            reach_wrist('L', Vector((-.08, -.48, 1.50)), Vector((-.80, .12, -.82)))
            left = rig.pose.bones['LowerArmL']
            display_frame = left.matrix @ left.bone.matrix_local.inverted()
            display = display_frame @ Vector((-.547, -.147, 1.27))
            offset = Vector((.21, -.018, .097 + .07*tap)) if not reviewing else Vector((.28, -.028, .125+.14*tap))
            target = display + offset
            arm_plane = Vector((.92, .14, -.71))
            if reviewing:
                reach_wrist('R', target, arm_plane)
            else:
                normal = (display_frame.to_3x3() @ Vector((0,-1,0))).normalized()
                tap_at(display + normal*(.024 + .088*tap), target)
        if panel is not None:
            reach_wrist('L', Vector((-.32,-.50,1.41)), Vector((-.65,.10,-.81)))
            tap_at(Vector((.29,-.723,1.56+.105*panel)), Vector((.344,-.574,1.62)))
        if carrying:
            for side, tag in ((-1,'L'), (1,'R')):
                reach_wrist(tag, Vector((side*.332,-.455,1.498+bounce)), Vector((side*.8,.08,-.85)))
                glove = rig.pose.bones['Fist'+tag]
                orient(glove, glove.head + Vector((-.003*side,-.024,-.114)))
        if guide:
            wrist = Vector((.561,-.123,1.171)).lerp(Vector((.902,-.310,1.655)),guide)
            reach_wrist('R', wrist, Vector((.80,.03,-.81)))
            glove = rig.pose.bones['FistR']
            orient(glove, glove.head + Vector((.87*guide,-.12*guide,-1+.98*guide)))
        for bone in rig.pose.bones:
            bone.keyframe_insert(data_path='rotation_quaternion', frame=frame, group=bone.name)

    actions = [('Idle',96), ('Work',72), ('Review',96), ('Acknowledge',54), ('Walk',28), ('Operate',72)]
    if costume == 'courier':
        actions.extend([('Carry',32),('Hold cargo',96)])
    if costume == 'guide':
        actions.append(('Guide',64))
    for name, duration in actions:
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        data.action = action
        frames = sorted(set(range(1,duration+2,4)) | {duration+1})
        for frame in frames:
            t = (frame-1)/duration
            cycle = t*tau
            blink = .10 if frame in (29, 73) else 1
            turn = {'Spine': (.015*cos(cycle), .028*sin(cycle), .016*sin(cycle))}
            bounce = 0
            console = None
            panel = None
            carrying = name in ('Carry','Hold cargo')
            guide = 0
            if name == 'Idle':
                turn.update(Head=(.045*sin(cycle+.3), -.05*sin(cycle), .14*sin(cycle)),
                            UpperArmR=(-.04+.025*sin(cycle), .03, 0), LowerArmR=(-.12,.025,0),
                            UpperArmL=(-.05,-.04,0), LowerArmL=(-.145-.032*sin(cycle),0,0))
            elif name == 'Work':
                tap = (cos(cycle*3) + 1)/2
                turn.update(Spine=(-.07, .024, -.04), Head=(.26+.035*sin(cycle), -.065, -.06),
                            FistL=(.05,0,.08), FistR=(-.29 + .24*tap,0,.1), FingersR=(-.32 + .35*tap,0,0))
                console = (tap, False)
            elif name == 'Review':
                thought = (1+sin(cycle))/2
                turn.update(Spine=(-.03,-.056,-.09), Head=(.14+.14*thought, .075, .18*sin(cycle)),
                            FistR=(.15-.26*thought,.05,0), FingersR=(-.33,0,0))
                console = (thought, True)
            elif name == 'Acknowledge':
                lift = sin(pi*t) ** 2
                turn.update(Head=(lift*.25*sin(tau*t),.12*lift,-.10*lift),
                            UpperArmR=(-1.04*lift, .08, -.21*lift), LowerArmR=(-1.12*lift,.03,-.10*lift),
                            FistR=(-.22*lift,.27*lift,.12*sin(cycle*3)*lift),
                            LowerArmL=(-.16,-.03,0))
            elif name == 'Operate':
                panel = (1 + cos(3*cycle))/2
                turn.update(Spine=(-.084,.006,-.034), Head=(.08+.04*sin(cycle),-.03,.035*sin(cycle)),
                            FingersR=(-.18+.17*panel,0,0))
            elif name == 'Guide':
                guide = max(0, min(1, (t-.095)*5, (.936-t)*5.4))
                guide = guide*guide*(3-2*guide)
                turn.update(Head=(.035*guide,-.033*guide,.36*guide),Chest=(0,.018*guide,.105*guide),
                            LowerArmL=(-.14,.04,0),FingersR=(.16*guide,.02*guide,.06))
            elif name == 'Hold cargo':
                turn.update(Spine=(.021,0,.012*sin(cycle)),Head=(.047+.011*sin(cycle),0,.058*sin(cycle)))
            else:
                step = sin(cycle)
                stride = .39 if carrying else .47
                turn.update(Chest=(.02, .04*sin(cycle), .08*step), Head=(.015,0,-.04*step),
                            ThighR=(stride*step, 0,.02), ThighL=(-stride*step,0,-.02),
                            ShinR=(.63*max(0,-cos(cycle)),0,0), ShinL=(.63*max(0,cos(cycle)),0,0),
                            BootR=(-.18*step,0,0), BootL=(.18*step,0,0),
                            UpperArmR=(-.48*step,.03,0), UpperArmL=(.48*step,-.03,0),
                            LowerArmR=(-.30,0,0), LowerArmL=(-.30,0,0))
                bounce = (.025 if carrying else .031)*(1-cos(2*cycle))
            sample(frame, turn, blink, bounce, console, panel, carrying, guide)
        slot = data.action_slot
        data.action = None
        track = data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 1, action)
        strip.action_slot = slot
        track.mute = name != 'Idle'
    data.use_nla = True


if __name__ == '__main__':
    looks = [
        ('luma-field', 'Field technician', ('82AFA3','364E4E','D6BD87','C2DDD0'), 'F-02',1),
        ('luma-studio', 'Studio operator', ('DD9D7B','4A4146','E5CD9E','F3C4A6'), 'S-04',-1),
        ('luma-review', 'Review facilitator', ('718F9F','3A4B57','ABCABB','C3D7DF'), 'R-07',1),
    ]
    for index, (asset, label, palette, code, badge) in enumerate(looks):
        rig, model = character(label, palette, code, badge)
        clips(rig)
        scene.frame_set(1)
        bpy.ops.object.select_all(action='DESELECT')
        rig.select_set(True)
        model.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.export_scene.gltf(filepath=str(output / (asset+'.glb')), use_selection=True,
                                 export_animations=True, export_animation_mode='NLA_TRACKS',
                                 export_optimize_animation_size=True, export_frame_range=False,
                                 export_all_vertex_colors=False)
        rig.location.x = (index-1)*1.72

    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.region_3d.view_location = (0, 0, 1.22)
                view.region_3d.view_distance = 5.85
                view.region_3d.view_rotation = Vector((2, -9, 2.1)).to_track_quat('Z', 'Y')
                view.shading.color_type = 'MATERIAL'
                view.overlay.show_overlays = False
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(source / 'crew.blend'), compress=True)
