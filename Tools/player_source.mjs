// Decode the project's own quantized character and motion sources into the local bake cache.
// Run npm install --prefix Saved/OperatorTools --ignore-scripts meshoptimizer@1.1.1 before baking.
import { readFileSync,writeFileSync,mkdirSync } from 'node:fs'
import { dirname,join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { MeshoptDecoder } from '../Saved/OperatorTools/node_modules/meshoptimizer/meshopt_decoder.mjs'
const root=dirname(dirname(fileURLToPath(import.meta.url)))
const source=join(root,'SourceArt/models/characters/real')
const cache=join(root,'Saved/FlowData/Operator')
const textures=join(root,'SourceArt/Press/Crew/Operator')
await MeshoptDecoder.ready
for(const dir of [cache,textures])mkdirSync(dir,{recursive:true})
for(const name of ['ch17','ch18','idle','walk','run','jump','run_jump','turn_right','turn_left','point','point_2','point_3','panel','carry_walk','carry','look','work_bench','pick_up','put_down','typing']){
    if(process.argv.includes('--run') && name!=='run') continue
    const file=readFileSync(join(source,name.startsWith('ch')?'':'anim',name+'.glb'))
    const size=file.readUInt32LE(12)
    const meta=JSON.parse(file.subarray(20,20+size))
    const bin=file.subarray(28+size)
    const blocks=[]
    let at=0
    for(const view of meta.bufferViews){
        const description=view.extensions?.EXT_meshopt_compression
        let bytes
        if(description){
            const {byteOffset=0,byteLength,mode,filter,count,byteStride}=description
            bytes=Buffer.alloc(count*byteStride)
            MeshoptDecoder.decodeGltfBuffer(bytes,count,byteStride,bin.subarray(byteOffset,byteOffset+byteLength),mode,filter)
            if (bytes.length!==view.byteLength)throw Error(name)
            delete view.extensions
        }else{
            const start=view.byteOffset||0
            bytes=bin.subarray(start,start+view.byteLength)
        }
        view.byteOffset=at
        view.buffer=0
        blocks.push(bytes)
        at+=bytes.length
    }
    // Extract embedded texture files verbatim. Retain the original surface UVs.
    for(const image of meta.images||[]){
        const key=image.name.includes('Normal')?'Normal':image.name.includes('rough')?'ORM':image.name.includes('1002')?'Hair':'Color'
        const ext=image.mimeType==='image/png'?'.png':'.jpg'
        writeFileSync(join(textures,(name==='ch18'?'T_ShiftAlt':'T_Operator')+key+ext),blocks[image.bufferView])
    }
    writeFileSync(join(cache,name+'.json'),JSON.stringify(meta))
    writeFileSync(join(cache,name+'.bin'),Buffer.concat(blocks))
    console.log(name,meta.nodes.length,'nodes',meta.accessors.length,'accessors')
}
