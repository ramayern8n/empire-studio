import * as T from "three";
export type Mouth = "smallD" | "bigD" | "frown" | "dash" | "smirk" | "grit" | "teethGrid" | "zigzag" | "smileU" | "wideU" | "o" | "scream" | "wavy" | "bigO" | "side" | "tongue" | "talkA" | "talkE" | "talkM";
export type FaceOpts = { mouth?: Mouth; blink?: boolean; look?: [number, number] };
type Limb = {
    lift?: number;
    spread?: number;
    bend?: number;
    twist?: number;
    thigh?: number;
    knee?: number;
    toe?: number;
};
export type MiniPose = FaceOpts & {
    face?: string;
    yaw?: number;
    tilt?: number;
    pitch?: number;
    lean?: number;
    roll?: number;
    left?: Limb;
    right?: Limb;
};
export declare const miniPoses: {
    smile: {
        face: string;
    };
    peek: {
        face: string;
        pitch: number;
        tilt: number;
        yaw: number;
        left: {
            lift: number;
            bend: number;
            twist: number;
            spread: number;
        };
        right: {
            lift: number;
            bend: number;
            twist: number;
            spread: number;
        };
    };
    rest: {};
    grin: {
        face: string;
        tilt: number;
    };
    tuck: {
        face: string;
        lean: number;
        pitch: number;
        left: {
            thigh: number;
            knee: number;
            toe: number;
            lift: number;
            bend: number;
            twist: number;
            spread: number;
        };
        right: {
            thigh: number;
            knee: number;
            toe: number;
            lift: number;
            bend: number;
            twist: number;
            spread: number;
        };
    };
    sad: {
        face: string;
        look: [number, number];
        tilt: number;
        yaw: number;
    };
    cry: {
        face: string;
        pitch: number;
        tilt: number;
    };
    shock: {
        face: string;
        look: [number, number];
        tilt: number;
    };
};
export declare function miniBrian(): {
    root: T.Group<T.Object3DEventMap>;
    pose: (p?: MiniPose) => void;
    limbs: {
        pose: (p?: Limb) => void;
        palm: T.Object3D<T.Object3DEventMap>;
        ankle: T.Group<T.Object3DEventMap>;
    }[];
    head: T.Group<T.Object3DEventMap>;
};
export {};
