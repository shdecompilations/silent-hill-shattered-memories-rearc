
namespace Effects {
    
    enum TrailSpace {
        TrailLocal = 0,
        TrailWorld = 1
    };

    class TrailKey { // 0x14
        public:
        /* 0x00 */ RwV3d *span;
        /* 0x04 */ RwReal intensity;
        /* 0x08 */ RwReal time;
        /* 0x0c */ RwV3d *span_tangent_in;
        /* 0x10 */ RwV3d *span_tangent_out;
        
    };
    
    class TrailInfo { // 0x1c
    public:
        /* 0x00 */ RwUInt8 num_locators;
        /* 0x02 */ short unsigned int locators[8];
        int pad[2];
        // /* 0x14 */ RWSDef *rws;
        // /* 0x18 */ RpClump *source_clump;
        
    };
    class TrailStack { // 0x1c
    private:
    	/* 0x00 */ TrailKey *m_Keys;
    	/* 0x04 */ RwInt32 m_num_locators;
    	/* 0x08 */ RwInt32 m_size;
    	/* 0x0c */ RwInt32 m_head;
    	/* 0x10 */ RwV3d *m_vertex_pool;
    	/* 0x14 */ TrailSpace m_space;
    	/* 0x18 */ RwInt32 STACK_SIZE;

    public:
    	TrailKey* Add();
        RwInt32 GetLength();
	    TrailKey & GetKey(RwInt32 index); // <- inline
    };
    
    class Trail { // 0xb8
    private:
        
        // static RwUInt8 MAX_INTERP_LOCATORS;
        /* 0x00 */ TrailInfo m_Info;
        /* 0x1c */ TrailStack *m_KeyStack;
        /* 0x20 */ TrailStack *m_RenderStack;
        // /* 0x24 */ RpClump *m_Clump;
        // /* 0x28 */ TrailAnimInterpolator *m_Anim;
        // /* 0x2c */ RwReal m_dv;
        int pad1[3];
        /* 0x30 */ RwUInt8 m_total_num_locators;
        /* 0x34 */ bool m_Dying;
        /* 0x38 */ bool m_Dead;
        // /* 0x3c */ RpAtomic *m_atomic;
        // /* 0x40 */ RwRaster *m_Raster;
        // /* 0x44 */ RwReal m_intensity_delta;
        int pad2[3];
        /* 0x48 */ RwReal m_Length;
        /* 0x4c */ RwReal m_TargetPolyLength;
        // /* 0x50 */ TrailKeyRef m_LastInterpolatedSpansTable[8];
        int pad3[17];
        /* 0x90 */ int m_LastInterpolatedSpansCount;
        /* 0x94 */ bool m_FirstUpdate;
        // /* 0x98 */ RwV3d m_WorldPosition;
        /* 0xa4 */ bool m_ApplyWorldMove;
        // /* 0xa8 */ RwV3d m_WorldMove;
        /* 0xb4 */ bool mLocal;
	    void Fade();
        
    public:
        void FadeToKill();
    };
}