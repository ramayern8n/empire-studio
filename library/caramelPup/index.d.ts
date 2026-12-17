import type {Group,Object3D} from "three";
type Point=[number,number,number];
export type PuppyPose={yaw?:number,pitch?:number,tilt?:number,lookX?:number,lookY?:number,
  blink?:number,ears?:number,open?:number,tongue?:number,brow?:number,
  sit?:number,tail?:number,left?:Point,right?:Point,pad?:number,step?:number};
export declare const puppyPoses:PuppyPose[];
export declare function puppy(parent:Object3D):{root:Group;head:Group;pose:(p?:PuppyPose)=>void};
