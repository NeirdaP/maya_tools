// ========================================================================= //
// Copyright 2019 SUPAMONKS_STUDIO                                           //
// Author: Pierre-Edouard Landes <pel@supamonks.com>                         //
//                                                                           //
// This program is free software: you can redistribute it and/or modify      //
// it under the terms of the GNU Lesser General Public License as            //
// published by the Free Software Foundation, either version 3 of the        //
// License, or (at your option) any later version.                           //
//                                                                           //
// This program is distributed in the hope that it will be useful,           //
// but WITHOUT ANY WARRANTY; without even the implied warranty of            //
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the             //
// GNU Lesser General Public License for more details.                       //
//                                                                           //
// You should have received a copy of the GNU Lesser General Public License  //
// along with this program.  If not, see <https://www.gnu.org/licenses/>.    //
//                                                                           //
// ========================================================================= //
#pragma once
#include <string>
#include <vrayplugins.h>

/////////////////////////
// struct VectorParm<Dim>
/////////////////////////
namespace stickerface
{
    template<int Dim>
    struct VectorParm
    {
        float data[Dim];

    public:
        inline
        VectorParm()
        {
            memset(data, 0, sizeof(float) * Dim);
        }

        inline
        VectorParm(const VectorParm& other)
        {
            copy(other);
        }

        inline
        VectorParm& operator=(const VectorParm& other)
        {
            copy(other);
            return *this;
        }

    private:
        inline
        void
        copy(const VectorParm& other)
        {
            memcpy(data, other.data, sizeof(float) * Dim);
        }
    };
}
