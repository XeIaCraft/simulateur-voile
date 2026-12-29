// Three.js et ses chargeurs, réunis en un fichier par construire.mjs. Le jeu les trouve dans THREE, comme avant.
import * as T from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { MeshoptSimplifier } from 'meshoptimizer/simplifier';
globalThis.THREE = { ...T, GLTFLoader, KTX2Loader, MeshoptDecoder, MeshoptSimplifier };
