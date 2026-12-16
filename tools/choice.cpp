// Offline four-way decision and a short, unconstrained evidence completion.
// Link against an installed llama.cpp. No model server or HTTP client.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include "llama.h"

int main(int argc,char**argv) {
    if (argc!=3) {
        std::cerr<<"usage: choice weights.gguf backend-directory\n";
        return 2;
    }
    ggml_backend_load_all_from_path(argv[2]);
    llama_backend_init();
    llama_model_params load=llama_model_default_params();
    load.n_gpu_layers=0;
    llama_model *model=llama_model_load_from_file(argv[1],load);
    if (!model) return 3;
    auto *dictionary=llama_model_get_vocab(model);
    llama_context_params config=llama_context_default_params();
    config.n_ctx=8192;
    config.n_batch=512;
    config.n_threads=4;
    config.n_threads_batch=4;
    llama_context *ctx=llama_init_from_model(model,config);
    if (!ctx) return 4;
    std::array<llama_token,4> labels;
    for (size_t k=0;k<labels.size();k++) {
        char c=static_cast<char>('A'+k);
        if (llama_tokenize(dictionary,&c,1,&labels[k],1,false,false)!=1) return 5;
    }
    size_t bytes;
    while(std::cin>>bytes) {
        if (std::cin.get()!='\n'||bytes>1000000) return 6;
        std::string input(bytes,0);
        if (!std::cin.read(input.data(),bytes)) return 7;
        auto tick=std::chrono::steady_clock::now();
        std::vector<llama_token> tokens(bytes+32);
        int length=llama_tokenize(dictionary,input.data(),bytes,tokens.data(),tokens.size(),false,true);
        if(length<=0||length+48>int(llama_n_ctx(ctx))) {
            std::cout<<length<<" 0 0 X\n"<<std::flush;
            continue;
        }
        llama_memory_clear(llama_get_memory(ctx),true);
        for (int pos=0;pos<length;pos+=512) {
            if (llama_decode(ctx,llama_batch_get_one(&tokens[pos],std::min(512,length-pos)))) return 8;
        }
        auto logits=llama_get_logits_ith(ctx,-1);
        int winner=0;
        for (int i=1;i<4;i++) if (logits[labels[i]]>logits[labels[winner]]) winner=i;
        llama_token t=labels[winner];
        std::string reply(1,static_cast<char>('A'+winner));
        int generated=1;
        while(generated<48) {
            if(llama_decode(ctx,llama_batch_get_one(&t,1))) return 9;
            logits=llama_get_logits_ith(ctx,-1);
            t=std::max_element(logits,logits+llama_vocab_n_tokens(dictionary))-logits;
            generated++;
            if(llama_vocab_is_eog(dictionary,t))break;
            char buffer[512];
            int n=llama_token_to_piece(dictionary,t,buffer,sizeof(buffer),0,true);
            if(n<=0)break;
            reply.append(buffer,n);
            if(reply.find_first_of("\r\n")!=std::string::npos)break;
        }
        const auto wall=std::chrono::duration_cast<std::chrono::milliseconds>(
           std::chrono::steady_clock::now()-tick).count();
        std::cout<<length<<" "<<generated<<" "<<wall<<" "
                 <<reply.substr(0,reply.find_first_of("\r\n"))<<"\n"<<std::flush;
    }
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
